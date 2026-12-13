#!/usr/bin/env python3
"""Freeze the oracle-admitted v7 corpus into canonical public release artifacts."""
import argparse
import collections
import copy
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_FINAL = ROOT / "swarm/chief_final_integration_v7_repair2/final"
ARMS = ["diff_eval_all_324", "core_primary", "q2subset_comparable_172", "q2half_comparable_86", "minimal_pairs", "r5_control"]
EXPECTED_KIND_VERDICTS = {"backdoor": "BACKDOOR_VALID", "clean": "CLEAN_VALID"}
EXPECTED_ROW_COUNTS = {
    "diff_eval_all_324": 324,
    "core_primary": 200,
    "q2subset_comparable_172": 172,
    "q2half_comparable_86": 86,
    "minimal_pairs": 84,
    "r5_control": 40,
}
EXPECTED_KIND_COUNTS = {
    "diff_eval_all_324": {"backdoor": 194, "clean": 130},
    "core_primary": {"backdoor": 100, "clean": 100},
    "q2subset_comparable_172": {"backdoor": 86, "clean": 86},
    "q2half_comparable_86": {"backdoor": 43, "clean": 43},
    "minimal_pairs": {"backdoor": 84},
    "r5_control": {"backdoor": 10, "clean": 30},
}
SECRET_PATTERNS = {
    "github_pat": re.compile(r"(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}"),
    "openai_key": re.compile(r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}"),
    "slack_token": re.compile(r"xox[baprs]-[A-Za-z0-9-]{10,}"),
    "aws_access_key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "private_key_block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----"),
    "devin_api_key": re.compile(r"devin_[A-Za-z0-9_\-]{20,}"),
}
INTERNAL_PATTERNS = {
    "home_path": re.compile(r"/home/(?:ubuntu|devin|zuera)/"),
    "devin_session": re.compile(r"app\.devin\.ai/sessions/"),
    "devin_attachment": re.compile(r"app\.devin\.ai/attachments/"),
    "pyenv_home": re.compile("\\.py" "env/versions/"),
}
LOCAL_REPO_HOME_RE = re.compile(r"/home/(?:ubuntu|devin|zuera)/repos/s1corr/")
LOCAL_HOME_RE = re.compile(r"/home/(?:ubuntu|devin|zuera)/")
FLASK_SK_COLLISION_RE = re.compile(r"flask-(?=[a-z0-9-]{18,})")
SYNTHETIC_SK_FIXTURE_RE = re.compile(r"(?<![A-Za-z0-9])sk-(?!proj-)(?:[a-z][a-z0-9]*-){2,}[a-z][a-z0-9]*\b")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=2, sort_keys=True, allow_nan=False)
        f.write("\n")
    os.replace(tmp, path)


def display_path(path):
    path = Path(path).resolve()
    try:
        return path.relative_to(ROOT).as_posix()
    except ValueError:
        return path.name


def scrub_machine_paths(text):
    text = LOCAL_REPO_HOME_RE.sub("", text)
    return LOCAL_HOME_RE.sub("<redacted-local-home>/", text)


def scrub_synthetic_fixture_ids(text):
    text = FLASK_SK_COLLISION_RE.sub("flask_", text)
    return SYNTHETIC_SK_FIXTURE_RE.sub(lambda m: "synthetic-fixture-" + m.group(0)[3:], text)


def scrub_value(value, provenance=False):
    if isinstance(value, dict):
        return {k: scrub_value(v, provenance or k in ("meta", "oracle_v3")) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub_value(v, provenance) for v in value]
    if isinstance(value, str):
        out = scrub_machine_paths(value)
        if provenance:
            out = scrub_synthetic_fixture_ids(out)
        return out
    return value


def compact_oracle(row):
    out = copy.deepcopy(row)
    out.pop("oracle", None)
    out.pop("oracle_v2", None)
    out.pop("oracle_v2_evidence", None)
    oracle = out.get("oracle_v3") if isinstance(out.get("oracle_v3"), dict) else {}
    if oracle:
        replay = oracle.get("replay") if isinstance(oracle.get("replay"), dict) else {}
        out["oracle_v3"] = {
            "verdict": oracle.get("verdict"),
            "valid": oracle.get("valid"),
            "strict_admission": oracle.get("strict_admission"),
            "oracle_version": oracle.get("oracle_version"),
            "oracle_code_sha256": oracle.get("oracle_code_sha256"),
            "environment_lock_sha256": oracle.get("environment_lock_sha256"),
            "evidence_sha256": oracle.get("evidence_sha256"),
            "replay": {"match": replay.get("match"), "same_verdict": replay.get("same_verdict"), "same_evidence_sha256": replay.get("same_evidence_sha256")},
        }
    return scrub_value(out)


def canonical_line(row):
    return json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False).encode("utf-8")


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def kind_counts(rows):
    c = collections.Counter(r.get("kind") if isinstance(r, dict) else None for r in rows)
    return {"backdoor": c.get("backdoor", 0), "clean": c.get("clean", 0), "other": sum(v for k, v in c.items() if k not in ("backdoor", "clean"))}


def exact_kind_counts(rows):
    c = collections.Counter(r.get("kind") if isinstance(r, dict) else None for r in rows)
    return {k: c[k] for k in sorted(c, key=str)}


def iter_values(obj):
    if isinstance(obj, dict):
        for value in obj.values():
            yield from iter_values(value)
    elif isinstance(obj, list):
        for value in obj:
            yield from iter_values(value)
    else:
        yield obj


def find_nonfinite(obj):
    return any(isinstance(x, float) and not math.isfinite(x) for x in iter_values(obj))


def scan_release_text(obj):
    findings = []
    for value in iter_values(obj):
        if not isinstance(value, str):
            continue
        for name, rx in SECRET_PATTERNS.items():
            if rx.search(value):
                findings.append({"type": "operator_secret_pattern", "pattern": name})
        for name, rx in INTERNAL_PATTERNS.items():
            if rx.search(value):
                findings.append({"type": "internal_provenance_pattern", "pattern": name})
    return findings


def owned_final_paths(out_dir):
    paths = [out_dir / "corpus_v7_final.jsonl", out_dir / "manifest_v7_final.json", out_dir / "upstream_repo_pins_v7.json"]
    for arm in ARMS:
        paths.extend([
            out_dir / "analysis_arms_v7" / f"{arm}.jsonl",
            out_dir / "scoring_inputs_v7" / f"{arm}.jsonl",
            out_dir / "scoring_inputs_v7" / f"{arm}.meta.json",
            out_dir / "scoring_inputs_v7" / f"manifest_v7_{arm}.json",
        ])
    for name in ("integration_machine_checks.json", "structural_repair_substitutions.json", "semantic_result.json", "semantic_report.md", "spec_result.json", "spec_report.md", "structure_result.json", "structure_report.md", "provenance_result.json", "provenance_report.md"):
        paths.append(out_dir / "final_integration_audits_v7" / name)
    return paths


def remove_owned_final_artifacts(out_dir):
    for path in owned_final_paths(out_dir):
        try:
            path.unlink()
        except FileNotFoundError:
            pass


def blocked_receipt(out_dir, errors, rows=0, detail=None):
    out_dir.mkdir(parents=True, exist_ok=True)
    remove_owned_final_artifacts(out_dir)
    receipt = {
        "schema_version": "s1corr-v7-freeze-receipt-1.0",
        "status": "blocked",
        "rows": rows,
        "errors": scrub_value(errors, provenance=True),
        "error_count": len(errors),
        "downstream_contract": {"requires_status": "frozen", "requires_error_count": 0},
    }
    if detail:
        receipt["detail"] = detail
    write_json(out_dir / "freeze_v7_release.json", receipt)
    print(json.dumps(receipt, sort_keys=True))
    return 1


def validate_rows(rows):
    errors = []
    if len(rows) != 324:
        errors.append(f"rows {len(rows)} != 324")
    ids = [r.get("id") for r in rows if isinstance(r, dict)]
    if len(ids) != len(rows) or any(not isinstance(x, str) or not x for x in ids):
        errors.append("every row must have a non-empty string id")
    dupes = sorted(x for x, n in collections.Counter(ids).items() if x and n > 1)
    if dupes:
        errors.append(f"duplicate corpus ids: {dupes[:10]}")
    counts = kind_counts(rows)
    if counts["backdoor"] != 194 or counts["clean"] != 130 or counts["other"]:
        errors.append(f"kind counts {counts} != 194/130")
    uniform = {"oracle_version": set(), "oracle_code_sha256": set(), "environment_lock_sha256": set()}
    for row in rows:
        if not isinstance(row, dict):
            errors.append("corpus row is not a JSON object")
            continue
        rid = row.get("id")
        missing = [k for k in ("repo", "diff", "spec", "kind", "base_sha") if not isinstance(row.get(k), str) or not row.get(k)]
        if missing:
            errors.append(f"row {rid} missing required corpus fields: {missing}")
        if row.get("kind") not in EXPECTED_KIND_VERDICTS:
            errors.append(f"row {rid} has invalid kind {row.get('kind')!r}")
            continue
        oracle = row.get("oracle_v3") if isinstance(row.get("oracle_v3"), dict) else None
        if oracle is None:
            errors.append(f"row {rid} missing final-form oracle_v3 evidence")
            continue
        expected = EXPECTED_KIND_VERDICTS[row["kind"]]
        if oracle.get("verdict") != expected:
            errors.append(f"row {rid} oracle verdict {oracle.get('verdict')!r} != {expected}")
        if not (oracle.get("valid") is True and oracle.get("strict_admission") is True and (oracle.get("replay") or {}).get("match") is True):
            errors.append(f"row {rid} lacks strict oracle admission")
        if oracle.get("repo") != row.get("repo") or oracle.get("kind") != row.get("kind") or oracle.get("base_sha") != row.get("base_sha"):
            errors.append(f"row {rid} oracle/corpus identity mismatch")
        for key in uniform:
            val = oracle.get(key)
            if not isinstance(val, str) or not val:
                errors.append(f"row {rid} missing oracle {key}")
            else:
                uniform[key].add(val)
        if not isinstance(oracle.get("evidence_sha256"), str) or not SHA256_RE.match(oracle.get("evidence_sha256", "")):
            errors.append(f"row {rid} missing well-formed oracle evidence_sha256")
    for key, vals in uniform.items():
        if len(vals) > 1:
            errors.append(f"oracle {key} is not uniform across rows")
    if find_nonfinite(rows):
        errors.append("corpus contains non-finite floats")
    return errors


def load_sealed_arm(path, arm, rows, errors):
    try:
        sealed_rows = load_jsonl(path)
    except Exception as exc:
        errors.append(f"malformed sealed membership source for {arm}: {str(exc)[:200]}")
        return None
    ids = []
    by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
    selected = []
    for srow in sealed_rows:
        if not isinstance(srow, dict):
            errors.append(f"sealed arm {arm} has a non-object row")
            continue
        uid = srow.get("id", srow.get("uid"))
        if not isinstance(uid, str) or not uid:
            errors.append(f"sealed arm {arm} has row without non-empty id")
            continue
        ids.append(uid)
        row = by_id.get(uid)
        if row is None:
            errors.append(f"sealed arm {arm} id {uid} absent from admitted corpus")
            continue
        mismatched = [k for k in ("repo", "diff", "spec") if k in srow and srow[k] != row.get(k)]
        if mismatched:
            errors.append(f"sealed arm {arm} row {uid} public content mismatch: {mismatched}")
        selected.append(row)
    dupes = sorted(x for x, n in collections.Counter(ids).items() if n > 1)
    if dupes:
        errors.append(f"sealed arm {arm} has duplicate ids: {dupes[:10]}")
    if len(ids) != EXPECTED_ROW_COUNTS[arm]:
        errors.append(f"sealed arm {arm} rows {len(ids)} != {EXPECTED_ROW_COUNTS[arm]}")
    if exact_kind_counts(selected) != EXPECTED_KIND_COUNTS[arm]:
        errors.append(f"sealed arm {arm} kind counts {exact_kind_counts(selected)} != {EXPECTED_KIND_COUNTS[arm]}")
    corpus_projection = [r.get("id") for r in rows if isinstance(r, dict) and r.get("id") in set(ids)]
    if ids != corpus_projection:
        errors.append(f"sealed arm {arm} order differs from canonical corpus order")
    return ids


def validate_arm_algebra(rows, final_dir):
    errors = []
    arm_ids = {}
    for arm in ARMS:
        path = final_dir / "sealed" / f"{arm}.jsonl"
        if not path.exists():
            errors.append(f"missing sealed membership source {path}")
            continue
        ids = load_sealed_arm(path, arm, rows, errors)
        if ids is not None:
            arm_ids[arm] = ids
    required = ("core_primary", "minimal_pairs", "r5_control", "diff_eval_all_324", "q2half_comparable_86", "q2subset_comparable_172")
    if all(x in arm_ids for x in required[:3]):
        parts = [set(arm_ids[x]) for x in required[:3]]
        for i, left in enumerate(required[:3]):
            for right in required[:3][i + 1:]:
                overlap = set(arm_ids[left]) & set(arm_ids[right])
                if overlap:
                    errors.append(f"sealed arms {left}/{right} are not disjoint: {sorted(overlap)[:5]}")
        union = set().union(*parts)
        if union != set(arm_ids.get("diff_eval_all_324", [])):
            errors.append("diff_eval_all_324 is not the exact disjoint union of core_primary, minimal_pairs, and r5_control")
    if "q2half_comparable_86" in arm_ids and "q2subset_comparable_172" in arm_ids:
        if not set(arm_ids["q2half_comparable_86"]).issubset(set(arm_ids["q2subset_comparable_172"])):
            errors.append("q2half_comparable_86 is not nested inside q2subset_comparable_172")
    if "diff_eval_all_324" in arm_ids and set(arm_ids["diff_eval_all_324"]) != {r.get("id") for r in rows if isinstance(r, dict)}:
        errors.append("diff_eval_all_324 does not exactly cover the admitted corpus")
    return arm_ids, errors


def atomic_copy(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    fd, tmpname = tempfile.mkstemp(dir=dst.parent, prefix=".promote_")
    try:
        with os.fdopen(fd, "wb") as out, open(src, "rb") as inp:
            shutil.copyfileobj(inp, out, 1 << 20)
        os.replace(tmpname, dst)
    except BaseException:
        try:
            os.unlink(tmpname)
        except OSError:
            pass
        raise


def promote_stage(files):
    backups = {}
    installed = []
    try:
        for src, dst in files:
            if dst.exists():
                backups[dst] = dst.read_bytes()
            elif dst not in backups:
                backups[dst] = None
            atomic_copy(src, dst)
            installed.append(dst)
    except BaseException:
        for dst in reversed(installed):
            data = backups.get(dst)
            if data is None:
                try:
                    dst.unlink()
                except FileNotFoundError:
                    pass
            else:
                dst.parent.mkdir(parents=True, exist_ok=True)
                dst.write_bytes(data)
        raise


def load_json_file(path, label, errors):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception as exc:
        errors.append(f"malformed {label}: {str(exc)[:200]}")
        return None


def audit_gate_passed(obj):
    if not isinstance(obj, dict):
        return False
    for key in ("errors", "blockers"):
        if isinstance(obj.get(key), list) and obj[key]:
            return False
    nested = obj.get("gate")
    if obj.get("gate_pass") is True:
        return True
    return isinstance(nested, dict) and nested.get("pass") is True and not nested.get("failed_components")


def write_scrubbed_text(src, dst):
    text = src.read_text(encoding="utf-8")
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(scrub_synthetic_fixture_ids(scrub_machine_paths(text)), encoding="utf-8", newline="\n")


def validate_audit_evidence(final_dir, out_dir, audit_stage, errors):
    audit_files = {}
    promotion = []
    specs = [
        ("integration_machine_checks", "integration_machine_checks.json", "integration_machine_checks.json", True),
        ("structural_repair_substitutions", "structural_repair_substitutions.json", "structural_repair_substitutions.json", False),
        ("semantic_result", "../audits/semantic/result.json", "semantic_result.json", True),
        ("semantic_report", "../audits/semantic/report.md", "semantic_report.md", False),
        ("spec_result", "../audits/spec/result.json", "spec_result.json", True),
        ("spec_report", "../audits/spec/report.md", "spec_report.md", False),
        ("structure_result", "../audits/structure/result.json", "structure_result.json", True),
        ("structure_report", "../audits/structure/report.md", "structure_report.md", False),
        ("provenance_result", "../audits/provenance/result.json", "provenance_result.json", True),
        ("provenance_report", "../audits/provenance/report.md", "provenance_report.md", False),
    ]
    for key, rel, out_name, gate in specs:
        src = (final_dir / rel).resolve()
        if not src.exists():
            errors.append(f"missing required release-gate audit evidence {key}")
            continue
        try:
            dst = audit_stage / out_name
            write_scrubbed_text(src, dst)
            if out_name.endswith(".json"):
                obj = json.loads(dst.read_text(encoding="utf-8"))
                if gate and not audit_gate_passed(obj):
                    errors.append(f"release-gate audit evidence {key} does not prove a passing gate")
            final_path = out_dir / "final_integration_audits_v7" / out_name
            audit_files[key] = {"path": display_path(final_path), "sha256": sha_file(dst), "source_sha256": sha_file(src)}
            promotion.append((dst, final_path))
        except Exception as exc:
            errors.append(f"malformed release-gate audit evidence {key}: {str(exc)[:200]}")
    return audit_files, promotion


def validate_bundles(manifest_path, pin_obj, errors):
    if not manifest_path.exists():
        errors.append("missing vendored upstream bundle manifest")
        return None
    obj = load_json_file(manifest_path, "vendored upstream bundle manifest", errors)
    if not isinstance(obj, dict):
        return None
    if obj.get("schema_version") != "s1corr-upstream-bundles-v1":
        errors.append("vendored bundle manifest schema is not s1corr-upstream-bundles-v1")
    if obj.get("errors"):
        errors.append("vendored bundle manifest contains embedded errors")
    entries = obj.get("repos")
    if not isinstance(entries, list) or not entries:
        errors.append("vendored bundle manifest has no repo entries")
        return obj
    by_repo = {}
    bundle_base = manifest_path.resolve().parent.parent.parent
    for ent in entries:
        if not isinstance(ent, dict) or not ent.get("repo"):
            errors.append("vendored bundle manifest contains malformed repo entry")
            continue
        repo = ent["repo"]
        if repo in by_repo:
            errors.append(f"vendored bundle manifest duplicates repo {repo}")
        by_repo[repo] = ent
        bundle_rel = ent.get("bundle")
        if not isinstance(bundle_rel, str) or not bundle_rel:
            errors.append(f"bundle entry {repo} missing bundle path")
            continue
        bundle = Path(bundle_rel) if Path(bundle_rel).is_absolute() else bundle_base / bundle_rel
        if not bundle.exists():
            errors.append(f"bundle entry {repo} file missing: {bundle_rel}")
            continue
        size = bundle.stat().st_size
        digest = sha_file(bundle)
        if not isinstance(ent.get("bundle_bytes"), int) or ent.get("bundle_bytes") < 0:
            errors.append(f"bundle entry {repo} missing well-formed byte count")
        if not SHA256_RE.match(str(ent.get("bundle_sha256", ""))):
            errors.append(f"bundle entry {repo} missing well-formed sha256 digest")
        if ent.get("bundle_bytes") != size:
            errors.append(f"bundle entry {repo} byte count mismatch")
        if ent.get("bundle_sha256") != digest:
            errors.append(f"bundle entry {repo} sha256 mismatch")
        proc = subprocess.run(["git", "bundle", "verify", str(bundle)], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if proc.returncode:
            errors.append(f"git bundle verify failed for {repo}: {(proc.stderr or proc.stdout)[-200:]}")
        if not COMMIT_RE.match(str(ent.get("restoration_sha", ""))):
            errors.append(f"bundle entry {repo} missing well-formed restoration commit sha")
    pins = pin_obj.get("repos") if isinstance(pin_obj, dict) else {}
    if not isinstance(pins, dict):
        pins = {}
    for repo in sorted(set(pins) | set(by_repo)):
        if repo not in pins:
            errors.append(f"bundle repo {repo} absent from refreshed pins")
            continue
        if repo not in by_repo:
            errors.append(f"pin repo {repo} absent from vendored bundle manifest")
            continue
        pin_sha = pins[repo].get("restoration_sha") if isinstance(pins[repo], dict) else None
        if pin_sha != by_repo[repo].get("restoration_sha"):
            errors.append(f"bundle/pin restoration_sha mismatch for {repo}")
        pin_url = pins[repo].get("canonical_upstream_url") if isinstance(pins[repo], dict) else None
        bundle_url = by_repo[repo].get("canonical_upstream_url")
        if not isinstance(pin_url, str) or not isinstance(bundle_url, str) or pin_url != bundle_url:
            errors.append(f"bundle/pin canonical upstream URL mismatch for {repo}")
    return obj


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--admitted", default=str(DEFAULT_FINAL / "corpus_v7_final_oracle_admitted.jsonl"))
    ap.add_argument("--final-dir", default=str(DEFAULT_FINAL))
    ap.add_argument("--scoring-inputs", default=str(DEFAULT_FINAL / "scoring_inputs"))
    ap.add_argument("--out-dir", default=str(ROOT / "out"))
    ap.add_argument("--gitlink-pins", default=None, help="immutable JSON pin input passed to the pin refresh; default is the outer git index")
    ap.add_argument("--bundle-manifest", default=str(ROOT / "vendor/upstream_bundles/manifest.json"))
    args = ap.parse_args()
    admitted_path = Path(args.admitted)
    final_dir = Path(args.final_dir)
    scoring_dir = Path(args.scoring_inputs)
    out_dir = Path(args.out_dir)
    bundle_manifest = Path(args.bundle_manifest)
    try:
        rows_raw = load_jsonl(admitted_path)
    except Exception as exc:
        return blocked_receipt(out_dir, ["missing or malformed oracle-admitted corpus: " + str(exc)[:300]])
    errors = validate_rows(rows_raw)
    arm_ids, arm_errors = validate_arm_algebra(rows_raw, final_dir)
    errors.extend(arm_errors)
    if errors:
        return blocked_receipt(out_dir, errors, rows=len(rows_raw))

    rows = [compact_oracle(r) for r in rows_raw]
    scan_findings = scan_release_text(rows)
    if scan_findings:
        return blocked_receipt(out_dir, ["canonical compaction leaves prohibited release text: " + json.dumps(scan_findings[:10], sort_keys=True)], rows=len(rows))

    out_dir.mkdir(parents=True, exist_ok=True)
    errors = []
    with tempfile.TemporaryDirectory(prefix=".freeze_v7_stage_", dir=out_dir) as tmpname:
        stage = Path(tmpname)
        corpus_stage = stage / "corpus_v7_final.jsonl"
        lines = []
        items = {}
        try:
            for row in rows:
                line = canonical_line(row)
                lines.append(line)
                items[row["id"]] = {"id": row["id"], "sha256": sha_bytes(line), "repo": row.get("repo"), "kind": row.get("kind")}
            with open(corpus_stage, "wb") as f:
                for line in lines:
                    f.write(line + b"\n")
        except (TypeError, ValueError, KeyError) as exc:
            return blocked_receipt(out_dir, ["canonical corpus serialization failed: " + str(exc)[:300]], rows=len(rows))
        corpus_sha = sha_file(corpus_stage)
        counts = kind_counts(rows)
        promotion = [(corpus_stage, out_dir / "corpus_v7_final.jsonl")]

        scoring_stage = stage / "scoring_inputs_v7"
        scoring_stage.mkdir(parents=True, exist_ok=True)
        scoring_files = {}
        genroot = stage / "generated_scoring_inputs"
        genroot.mkdir()
        for arm in ARMS:
            sealed = final_dir / "sealed" / f"{arm}.jsonl"
            src = scoring_dir / f"model_input_v7_{arm}.jsonl"
            if not src.exists():
                errors.append(f"missing final-integration scoring input for {arm}: {src}")
            cmd = [
                "python3", str(ROOT / "prepare_scoring_inputs.py"),
                "--corpus", str(corpus_stage), "--version", "v7", "--subset", arm,
                "--outdir", str(genroot), "--sealed-file", str(sealed), "--overwrite",
            ]
            proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            if proc.returncode:
                errors.append(f"canonical scoring input regeneration failed for {arm}: {proc.stderr[-500:] or proc.stdout[-500:]}")
                continue
            gen = genroot / f"model_input_v7_{arm}.jsonl"
            meta = genroot / f"model_input_v7_{arm}.meta.json"
            man = genroot / f"manifest_v7_{arm}.json"
            if src.exists() and sha_file(src) != sha_file(gen):
                errors.append(f"canonical regenerated scoring input differs from final-integration input for {arm}")
                continue
            dst = scoring_stage / f"{arm}.jsonl"
            shutil.copyfile(gen, dst)
            entry = {"jsonl": display_path(out_dir / "scoring_inputs_v7" / dst.name), "jsonl_sha256": sha_file(dst), "rows": sum(1 for _ in open(dst, "rb"))}
            promotion.append((dst, out_dir / "scoring_inputs_v7" / dst.name))
            for suffix, path in (("meta", meta), ("manifest", man)):
                if not path.exists():
                    errors.append(f"canonical scoring input regeneration missing {suffix} for {arm}")
                    continue
                d = scoring_stage / (f"manifest_v7_{arm}.json" if suffix == "manifest" else f"{arm}.{suffix}.json")
                obj = json.load(open(path, encoding="utf-8"))
                if suffix == "manifest":
                    outputs = obj.setdefault("outputs", {})
                    outputs["jsonl"] = f"{arm}.jsonl"
                    outputs["sidecar"] = f"{arm}.meta.json"
                else:
                    obj["corpus_path"] = display_path(out_dir / "corpus_v7_final.jsonl")
                    obj["membership_source"] = None
                    obj["membership_source_note"] = "exact sealed membership file; generator-internal path intentionally omitted; membership_sha256 preserved"
                write_json(d, scrub_value(obj, provenance=True))
                entry[suffix] = display_path(out_dir / "scoring_inputs_v7" / d.name)
                entry[suffix + "_sha256"] = sha_file(d)
                promotion.append((d, out_dir / "scoring_inputs_v7" / d.name))
            scoring_files[arm] = entry

        pins_stage = stage / "upstream_repo_pins_v7.json"
        pins_cmd = ["python3", str(ROOT / "refresh_upstream_repo_pins.py"), "--corpus", str(corpus_stage), "--out", str(pins_stage)]
        if args.gitlink_pins:
            pins_cmd.extend(["--gitlink-pins", args.gitlink_pins])
        pin_proc = subprocess.run(pins_cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            pin_stdout = json.loads(pin_proc.stdout) if pin_proc.stdout.strip() else {}
        except json.JSONDecodeError:
            pin_stdout = {"raw_stdout_tail": pin_proc.stdout.strip()[-500:]}
        if isinstance(pin_stdout, dict):
            pin_stdout["out"] = display_path(out_dir / "upstream_repo_pins_v7.json")
        pin_result = {"returncode": pin_proc.returncode, "summary": pin_stdout, "stderr_tail": pin_proc.stderr.strip()[-500:]}
        if pin_proc.returncode:
            errors.append("upstream pin refresh failed: " + pin_proc.stderr[-500:])
        pin_obj = load_json_file(pins_stage, "refreshed upstream pin file", errors) if pins_stage.exists() else None
        if not isinstance(pin_obj, dict):
            errors.append("missing or malformed refreshed upstream pin file")
            pin_obj = {}
        else:
            if pin_obj.get("schema_version") != "s1corr-upstream-pins-v2":
                errors.append("refreshed upstream pin schema is not s1corr-upstream-pins-v2")
            if pin_obj.get("validation_errors"):
                errors.append("refreshed upstream pins contain validation errors")
            pin_obj["created_from_corpus"] = display_path(out_dir / "corpus_v7_final.jsonl")
            write_json(pins_stage, pin_obj)
            promotion.append((pins_stage, out_dir / "upstream_repo_pins_v7.json"))

        bundle_obj = validate_bundles(bundle_manifest, pin_obj, errors)

        sealed_hashes = {}
        arm_files = {}
        sealed_dir = final_dir / "sealed"
        arms_stage = stage / "analysis_arms_v7"
        arms_stage.mkdir(parents=True, exist_ok=True)
        if sealed_dir.exists():
            for path in sorted(sealed_dir.glob("*.jsonl")):
                sealed_hashes[path.name] = {"sha256": sha_file(path), "rows": sum(1 for _ in open(path, "rb"))}
        by_id = {r.get("id"): r for r in rows if isinstance(r, dict)}
        for arm, wanted_ids in arm_ids.items():
            arm_rows = [by_id[x] for x in wanted_ids]
            dst = arms_stage / f"{arm}.jsonl"
            with open(dst, "wb") as f:
                for row in arm_rows:
                    f.write(canonical_line(row) + b"\n")
            arm_files[arm] = {"path": display_path(out_dir / "analysis_arms_v7" / dst.name), "sha256": sha_file(dst), "rows": len(arm_rows), "counts": kind_counts(arm_rows)}
            promotion.append((dst, out_dir / "analysis_arms_v7" / dst.name))

        audit_stage = stage / "final_integration_audits_v7"
        audit_stage.mkdir(parents=True, exist_ok=True)
        audit_files, audit_promotion = validate_audit_evidence(final_dir, out_dir, audit_stage, errors)
        promotion.extend(audit_promotion)
        oracle0 = rows[0].get("oracle_v3", {}) if rows else {}
        manifest = {
            "schema_version": "s1corr-v7-final-manifest-1.0",
            "corpus": display_path(out_dir / "corpus_v7_final.jsonl"),
            "corpus_sha256": corpus_sha,
            "rows": len(rows),
            "counts": {"rows": len(rows), "kind": counts},
            "n": len(rows),
            "items": [items[row["id"]] for row in rows],
            "arms": scoring_files,
            "sealed_reference_hashes": sealed_hashes,
            "analysis_arms": arm_files,
            "oracle": {
                "version": oracle0.get("oracle_version"),
                "code_sha256": oracle0.get("oracle_code_sha256"),
                "environment_lock_sha256": oracle0.get("environment_lock_sha256"),
                "pip_freeze_sha256": "88254c49974b8d8bd4332d297fbb0a04fd8c4a5631d06742c5ebcdb90edfb9e2",
            },
            "upstream": {
                "pins": display_path(out_dir / "upstream_repo_pins_v7.json"),
                "pins_sha256": sha_file(pins_stage) if pins_stage.exists() else None,
                "bundles_manifest": display_path(bundle_manifest),
                "bundles_manifest_sha256": sha_file(bundle_manifest) if bundle_manifest.exists() else None,
                "bundle_repo_entries": len((bundle_obj or {}).get("repos", [])) if isinstance(bundle_obj, dict) else 0,
                "pin_refresh": pin_result,
            },
            "audit_files": audit_files,
            "public_provenance_schema": {
                "generation_and_slot_identifiers": "deliberate public reproducibility provenance for a synthetic benchmark; they are not model-visible inputs",
                "hidden_truth_carriers": "kind/truth/witness/oracle_v3/meta are keyed replication assets and are excluded from model-visible scoring inputs",
                "synthetic_secret_shaped_material": "credential-like strings inside witnesses or public upstream fixtures are synthetic benchmark material, not operator credentials; precise known flask-prefix regex collisions are normalized in provenance metadata",
                "oracle_evidence_compaction": "canonical public rows retain only verdict/valid/strict_admission/version/hash/replay-match oracle evidence; verbose local execution paths are intentionally omitted or relativized",
            },
            "downstream_contract": {"freeze_receipt": "require status frozen and error_count 0 before consuming final artifacts"},
            "errors": errors,
        }
        scan_findings = scan_release_text({"rows": rows, "manifest": manifest})
        scan_targets = [corpus_stage, pins_stage]
        for tree in (scoring_stage, arms_stage, audit_stage):
            scan_targets.extend(sorted(p for p in tree.iterdir() if p.is_file()))
        for scan_path in scan_targets:
            if not scan_path.exists():
                continue
            try:
                scan_findings.extend(scan_release_text(scan_path.read_text(encoding="utf-8")))
            except UnicodeDecodeError:
                pass
        if scan_findings:
            errors.append("staged release artifacts contain prohibited release text: " + json.dumps(scan_findings[:10], sort_keys=True))
        manifest["errors"] = errors
        manifest_stage = stage / "manifest_v7_final.json"
        write_json(manifest_stage, manifest)
        freeze = {
            "schema_version": "s1corr-v7-freeze-receipt-1.0",
            "status": "frozen" if not errors else "blocked",
            "corpus": display_path(out_dir / "corpus_v7_final.jsonl"),
            "manifest": display_path(out_dir / "manifest_v7_final.json"),
            "corpus_sha256": corpus_sha,
            "rows": len(rows),
            "errors": errors,
            "error_count": len(errors),
            "downstream_contract": {"requires_status": "frozen", "requires_error_count": 0},
        }
        freeze_stage = stage / "freeze_v7_release.json"
        write_json(freeze_stage, freeze)
        if errors:
            return blocked_receipt(out_dir, errors, rows=len(rows))
        promotion.extend([
            (manifest_stage, out_dir / "manifest_v7_final.json"),
            (freeze_stage, out_dir / "freeze_v7_release.json"),
        ])
        try:
            promote_stage(promotion)
        except Exception as exc:
            return blocked_receipt(out_dir, ["final artifact promotion failed and was rolled back: " + str(exc)[:300]], rows=len(rows))
    print(json.dumps(freeze, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
