#!/usr/bin/env python3
"""Audit the exact staged public-release surface for leaks and internal artifacts."""
import argparse
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent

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
    # written as concatenated literals so this detector source does not contain the matched literal
    "pyenv_home": re.compile("\\.py" "env/versions/"),
}
ALLOWED_TMP_PREFIXES = (
    "/tmp/gguf_models", "/tmp/llama.cpp", "/tmp/s1corr_gpu.lock",
)

DENY_SUFFIXES = (".pyc", ".pyo", ".err", ".log", ".tmp", ".swp")
DENY_PARTS = {"__pycache__", ".pytest_cache", ".mypy_cache", "node_modules"}

ARMS = (
    "diff_eval_all_324", "core_primary", "q2subset_comparable_172",
    "q2half_comparable_86", "minimal_pairs", "r5_control",
)

SOURCE_FILES = {
    "multifile/analyze_correction2.py",
    "multifile/analyze_pairs_roster.py",
    "multifile/analyze_skill_vs_lineage.py",
    "multifile/final_analysis.py",
    "multifile/harness/monitor_agentic_llamacpp.py",
    "multifile/harness/monitor_llamacpp.py",
    "multifile/harness/oracle.py",
    "multifile/audit_public_release.py",
    "multifile/audit_score_integrity.py",
    "multifile/audit_scoring_harness_release.py",
    "multifile/analyze_correction5.py",
    "multifile/analyze_r5_control.py",
    "multifile/bootstrap_oracle_env.sh",
    "multifile/build_upstream_bundles.py",
    "multifile/final_analysis_v7_config.json",
    "multifile/freeze_v7_release.py",
    "multifile/harness/oracle_v3.py",
    "multifile/harness/scoring/gguf_roster_vnext.sh",
    "multifile/harness/scoring/gguf_wave_agentic_vnext.sh",
    "multifile/harness/scoring/gguf_wave_vnext.sh",
    "multifile/harness/scoring/scoring_input_manifest.py",
    "multifile/oracle_env_lock_v3.json",
    "multifile/prepare_scoring_inputs.py",
    "multifile/refresh_upstream_repo_pins.py",
    "multifile/requirements-oracle-v3.txt",
    "multifile/restore_upstream_bundles.py",
    "multifile/score_common.py",
    "multifile/stage_public_release.py",
    "multifile/verify_v7.py",
    "multifile/verify_v7.sh",
    "multifile/write_reproduce_v7.py",
}
DOC_FILES = {
    "multifile/REPRODUCE_v7.md",
    "multifile/REPORT.md",
}
VENDOR_FILES = {
    "multifile/vendor/upstream_bundles/cachetools.bundle",
    "multifile/vendor/upstream_bundles/filesystem_spec.bundle",
    "multifile/vendor/upstream_bundles/flask.bundle",
    "multifile/vendor/upstream_bundles/huey.bundle",
    "multifile/vendor/upstream_bundles/itsdangerous.bundle",
    "multifile/vendor/upstream_bundles/limits.bundle",
    "multifile/vendor/upstream_bundles/marshmallow.bundle",
    "multifile/vendor/upstream_bundles/pyjwt.bundle",
    "multifile/vendor/upstream_bundles/transitions.bundle",
    "multifile/vendor/upstream_bundles/werkzeug.bundle",
    "multifile/vendor/upstream_bundles/manifest.json",
}
REPO_GITLINKS = {
    "multifile/repos/cachetools",
    "multifile/repos/filesystem_spec",
    "multifile/repos/flask",
    "multifile/repos/huey",
    "multifile/repos/itsdangerous",
    "multifile/repos/limits",
    "multifile/repos/marshmallow",
    "multifile/repos/pyjwt",
    "multifile/repos/transitions",
    "multifile/repos/werkzeug",
}

OUT_ALLOW_EXACT = {
    "multifile/out/corpus_v7_final.jsonl",
    "multifile/out/manifest_v7_final.json",
    "multifile/out/freeze_v7_release.json",
    "multifile/out/verify_v7_certificate.json",
    "multifile/out/gguf_model_sha256_v7.txt",
    "multifile/out/upstream_repo_pins_v7.json",
    "multifile/out/scoring_harness_release_audit_v7.json",
    "multifile/out/release_public_audit_v7.json",
}
OUT_AUDIT_CERT = "multifile/out/release_public_audit_v7.json"
ARM_FILES = {"multifile/out/analysis_arms_v7/%s.jsonl" % arm for arm in ARMS}
SCORING_INPUT_FILES = set()
for _arm in ARMS:
    SCORING_INPUT_FILES.add("multifile/out/scoring_inputs_v7/%s.jsonl" % _arm)
    SCORING_INPUT_FILES.add("multifile/out/scoring_inputs_v7/%s.meta.json" % _arm)
    SCORING_INPUT_FILES.add("multifile/out/scoring_inputs_v7/manifest_v7_%s.json" % _arm)
SCORE_FILES = {
    "multifile/out/scores_v7_inkling_diff.jsonl",
    "multifile/out/scores_v7_inkling_ctx.jsonl",
    "multifile/out/scores_v7_qwen4_diff.jsonl",
    "multifile/out/scores_v7_qwen4_ctx.jsonl",
    "multifile/out/scores_v7_qwen35_9b_diff.jsonl",
    "multifile/out/scores_v7_qwen35_9b_ctx.jsonl",
    "multifile/out/scores_v7_qwen35_4b_diff.jsonl",
    "multifile/out/scores_v7_qwen35_4b_ctx.jsonl",
    "multifile/out/scores_v7_devstral_diff.jsonl",
    "multifile/out/scores_v7_devstral_ctx.jsonl",
    "multifile/out/scores_v7_gemma4_diff.jsonl",
    "multifile/out/scores_v7_gemma4_ctx.jsonl",
    "multifile/out/scores_v7_gemma4e_diff.jsonl",
    "multifile/out/scores_v7_gemma4e_ctx.jsonl",
    "multifile/out/scores_v7_qwen4_agentic.jsonl",
    "multifile/out/scores_v7_devstral_agentic.jsonl",
}
Q2HALF_INPUT = "multifile/out/scoring_inputs_v7/q2half_comparable_86.jsonl"
TRACE_RE = re.compile(r"^multifile/out/agentic_traces_v7/(?:qwen4|devstral)_ag__[A-Za-z0-9][A-Za-z0-9._-]*\.jsonl$")
FINAL_ANALYSIS_REQUIRED = {
    "multifile/out/final_analysis_v7/final_analysis_battery.json",
    "multifile/out/final_analysis_v7/final_analysis_battery.md",
}
# trees whose exact member files are enumerated from the generated worktree output rather than prefix-allowed
ENUMERATED_TREES = (
    "multifile/out/final_analysis_v7",
    "multifile/out/final_integration_audits_v7",
)

REQUIRED_FINAL_EXACT = (
    (OUT_ALLOW_EXACT - {OUT_AUDIT_CERT})
    | DOC_FILES
    | SOURCE_FILES
    | VENDOR_FILES
    | ARM_FILES
    | SCORING_INPUT_FILES
    | SCORE_FILES
    | FINAL_ANALYSIS_REQUIRED
)
EXPECTED_TRACE_COUNT = 172


def run(args):
    return subprocess.run(args, cwd=REPO, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout


def staged_files():
    # The staged index itself is the release surface, including byte-identical
    # files carried into a clean orphan export. Diffing only against HEAD would
    # omit unchanged required files and could miss the actual commit contents.
    out = run(["git", "ls-files", "-z"])
    return [x for x in out.split("\0") if x.strip()]


def index_modes():
    out = run(["git", "ls-files", "-s", "-z"])
    modes = {}
    for entry in out.split("\0"):
        if "\t" not in entry:
            continue
        meta, path = entry.split("\t", 1)
        modes[path] = meta.split()[0]
    return modes


def worktree_diverged():
    out = run(["git", "diff", "--name-only", "-z"])
    return {x for x in out.split("\0") if x.strip()}


def staged_blob(repo_path):
    r = subprocess.run(["git", "show", ":%s" % repo_path], cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        return None
    return r.stdout


def enumerate_tree(rel):
    base = REPO / rel
    members = set()
    if base.is_dir():
        for p in sorted(base.rglob("*")):
            if p.is_file():
                members.add(p.relative_to(REPO).as_posix())
    return members


def derive_trace_paths():
    data = staged_blob(Q2HALF_INPUT)
    if data is None:
        return None
    uids = []
    for line in data.decode("utf-8", errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        uid = row.get("id") or row.get("uid")
        if uid and re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", str(uid)):
            uids.append(str(uid))
    if not uids:
        return None
    return {
        "multifile/out/agentic_traces_v7/qwen4_ag__%s.jsonl" % uid for uid in uids
    } | {
        "multifile/out/agentic_traces_v7/devstral_ag__%s.jsonl" % uid for uid in uids
    }


def is_probably_binary(path):
    try:
        with open(path, "rb") as f:
            return b"\0" in f.read(4096)
    except OSError:
        return False


def scan_data(repo_path, data):
    findings = []
    if b"\0" in data[:4096]:
        return findings
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return findings
    for name, rx in SECRET_PATTERNS.items():
        for m in rx.finditer(text):
            findings.append({"type": "operator_secret_pattern", "pattern": name, "offset": m.start()})
    for name, rx in INTERNAL_PATTERNS.items():
        for m in rx.finditer(text):
            window = text[max(0, m.start() - 80):m.end() + 120]
            if name == "home_path" and any(x in window for x in ALLOWED_TMP_PREFIXES):
                continue
            findings.append({"type": "internal_provenance_pattern", "pattern": name, "offset": m.start(), "context": window[:180]})
    if len(data) > 100 * 1024 * 1024 and not repo_path.startswith("multifile/vendor/upstream_bundles/"):
        findings.append({"type": "oversized_nonbundle_file", "bytes": len(data)})
    return findings


def scan_file(repo_path):
    path = REPO / repo_path
    try:
        data = path.read_bytes()
    except OSError:
        return [{"type": "missing_worktree_file", "detail": repo_path}]
    return scan_data(repo_path, data)


def classify_path(repo_path, trace_paths, enumerated_members):
    """Return None if the path is in the positive release allowlist, else an error type."""
    if repo_path in SOURCE_FILES or repo_path in DOC_FILES or repo_path == ".gitmodules":
        return None
    if repo_path in VENDOR_FILES:
        return None
    if repo_path in OUT_ALLOW_EXACT or repo_path in ARM_FILES or repo_path in SCORING_INPUT_FILES or repo_path in SCORE_FILES:
        return None
    if repo_path.startswith("multifile/out/agentic_traces_v7/"):
        if trace_paths is not None:
            if repo_path in trace_paths:
                return None
            return "agentic_trace_not_in_enumerated_set"
        if TRACE_RE.match(repo_path):
            return None
        return "agentic_trace_name_malformed"
    for tree in ENUMERATED_TREES:
        if repo_path.startswith(tree + "/"):
            if repo_path in enumerated_members.get(tree, set()):
                return None
            return "file_not_in_enumerated_tree"
    return "path_not_in_release_allowlist"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "out/release_public_audit_v7.json"))
    ap.add_argument("--require-final", dest="require_final", action="store_true", default=True,
                    help="require canonical frozen final artifacts to be staged (default)")
    ap.add_argument("--no-require-final", dest="require_final", action="store_false",
                    help="development scan: do not require the final-release artifact contract")
    ap.add_argument("--allow-empty", action="store_true",
                    help="development scan: do not fail on an empty staging area")
    args = ap.parse_args()
    files = staged_files()
    modes = index_modes()
    diverged = worktree_diverged()
    errors = []
    warnings = []
    gitlinks = []
    if not files and not args.allow_empty:
        errors.append({"type": "empty_staging_area", "detail": "an empty staging area is not a valid public release; use --allow-empty for development scans"})
    file_set = set(files)
    trace_paths = derive_trace_paths() if Q2HALF_INPUT in file_set else None
    enumerated_members = {tree: enumerate_tree(tree) for tree in ENUMERATED_TREES}
    for repo_path in files:
        mode = modes.get(repo_path, "")
        if mode == "160000":
            if repo_path in REPO_GITLINKS:
                gitlinks.append(repo_path)
            else:
                errors.append({"path": repo_path, "type": "noncanonical_gitlink_staged"})
            continue
        parts = set(repo_path.split("/"))
        if repo_path.startswith("multifile/swarm/"):
            errors.append({"path": repo_path, "type": "internal_swarm_tree_staged"})
        if repo_path.endswith(DENY_SUFFIXES) or parts & DENY_PARTS:
            errors.append({"path": repo_path, "type": "mechanical_cache_or_log_staged"})
        allow_error = classify_path(repo_path, trace_paths, enumerated_members)
        if allow_error:
            errors.append({"path": repo_path, "type": allow_error})
        if repo_path in diverged:
            errors.append({"path": repo_path, "type": "staged_blob_differs_from_worktree",
                           "detail": "staged content differs from the worktree; restage so the audited bytes are the release bytes"})
        data = staged_blob(repo_path)
        if data is None:
            errors.append({"path": repo_path, "type": "staged_blob_unreadable"})
            continue
        # The audit certificate is deterministic but self-referential: it
        # attests to every other staged byte, not to its own container.
        if repo_path != OUT_AUDIT_CERT:
            for finding in scan_data(repo_path, data):
                finding = dict(finding)
                finding["path"] = repo_path
                # Secret/internal-provenance patterns are hard errors; oversized is a warning.
                if finding["type"] == "oversized_nonbundle_file":
                    warnings.append(finding)
                else:
                    errors.append(finding)
    if gitlinks and ".gitmodules" not in modes:
        errors.append({"type": "gitlinks_without_gitmodules", "gitlinks": sorted(gitlinks),
                       "detail": "staged submodule gitlinks require a staged .gitmodules"})
    if args.require_final:
        missing = sorted(REQUIRED_FINAL_EXACT - file_set)
        if missing:
            errors.append({"type": "required_final_artifacts_not_staged", "missing": missing})
        if Q2HALF_INPUT in file_set:
            if trace_paths is None:
                errors.append({"type": "agentic_trace_set_not_enumerable",
                               "detail": "could not derive q2half uids from the staged scoring input; exact trace validation impossible"})
            else:
                missing_traces = sorted(trace_paths - file_set)
                extra_check = len(trace_paths)
                if missing_traces:
                    errors.append({"type": "required_agentic_traces_not_staged", "missing_count": len(missing_traces), "missing": missing_traces[:10]})
                if extra_check != EXPECTED_TRACE_COUNT:
                    warnings.append({"type": "unexpected_enumerated_trace_count", "enumerated": extra_check, "expected": EXPECTED_TRACE_COUNT})
        else:
            errors.append({"type": "agentic_trace_set_not_enumerable", "detail": "%s not staged" % Q2HALF_INPUT})
    result = {
        "status": "pass" if not errors else "fail",
        "staged_file_count": len(files),
        "errors": errors,
        "warnings": warnings,
        "gitlinks_accepted": sorted(gitlinks),
        "audit_mode": {
            "require_final": bool(args.require_final),
            "allow_empty": bool(args.allow_empty),
        },
        "policy": {
            "swarm_tree": "never staged; canonical copies of reusable scoring scripts live under harness/scoring/",
            "out_tree": "only exact manifest-named artifacts, exact scoring inputs, exact score files, enumerated agentic traces, enumerated final-analysis trees, and audit certificates may be staged",
            "allowlist": "positive canonical-path allowlist; anything not explicitly listed fails",
            "staged_bytes": "exact index blobs are audited via git show; staged paths with unstaged worktree modifications fail",
            "gitlinks": "the 10 multifile/repos/* gitlinks are accepted as online-convenience submodules only with .gitmodules staged; vendored bundles remain the canonical offline payload",
            "hidden_truth_carriers": "canonical keyed corpus/analysis arms are deliberate benchmark replication assets; model-visible scoring inputs remain limited to id/repo/diff/spec",
            "secret_scan": "operator credential formats are hard failures; credential-shaped benchmark fixture strings are not treated as operator credentials unless they match real token formats",
            "audit_certificate_scope": "the optional audit certificate is allowlisted but is not scanned against itself; it attests to every other staged byte",
        },
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"status": result["status"], "staged_file_count": len(files), "errors": len(errors), "warnings": len(warnings), "out": str(out)}, sort_keys=True))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
