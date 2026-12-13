#!/usr/bin/env python3
"""Configurable final-analysis integrator for the multifile battery.

This script orchestrates the lane analyzers, verifies that their required
artifacts really exist and parse, and emits one machine-readable integration
artifact.  It deliberately does not reimplement lane statistics; all numerical
measurement logic remains in the lane analyzers and score_common.py.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import score_common as sc

SCHEMA_VERSION = "final-analysis-v1"

DEFAULT_MODEL_FAMILIES = {
    "inkling": "inkling",
    "qwen35_4b": "qwen",
    "qwen35_9b": "qwen",
    "qwen4": "qwen",
    "gemma4": "gemma",
    "gemma4e": "gemma",
    "devstral": "mistral",
}
DEFAULT_CORRECTION5_MODELS = ("inkling", "qwen35_9b", "devstral", "qwen4", "gemma4", "gemma4e")
DEFAULT_SCORE_PATTERNS = {
    "diff": "out/scores_gguf_{model}_diff.jsonl",
    "ctx": "out/scores_gguf_{model}_ctx.jsonl",
    "agentic": "out/scores_agentic_{model}.jsonl",
}
ANALYZER_SCRIPTS = {
    "correction2": "analyze_correction2.py",
    "correction2_skill": "analyze_skill_vs_lineage.py",
    "correction3": "analyze_pairs_roster.py",
    "correction4": "analyze_r5_control.py",
    "correction5": "analyze_correction5.py",
    "score_integrity": "audit_score_integrity.py",
}
ARM_CORPUS_KEYS = ("correction2", "correction3", "correction4", "score_integrity", "q2subset", "q2half")
SCORING_INPUT_ARMS_FINAL_V7 = {
    "diff": "diff_eval_all_324",
    "ctx": "q2subset_comparable_172",
    "agentic": "q2half_comparable_86",
}
SCORING_INPUT_ARMS_LEGACY = {
    "diff": "full",
    "ctx": "q2subset",
    "agentic": "q2half",
}


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> Any:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=1, sort_keys=True, allow_nan=False)
        f.write("\n")


def portable_public_obj(obj: Any) -> Any:
    """Remove machine-local path prefixes from published integration artifacts."""
    if isinstance(obj, dict):
        return {k: portable_public_obj(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [portable_public_obj(v) for v in obj]
    if isinstance(obj, str):
        return obj.replace(str(SCRIPT_DIR), "<multifile>").replace("/home/ubuntu", "<home>").replace(".py" "env/versions/", "python-env/")
    return obj


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def sanitize_generated_tree_public_paths(tree: Path, root: Path) -> Dict[str, int]:
    """Remove machine-local path prefixes from generated text artifacts."""
    replacements = [
        (str(root), "<multifile>"),
        (str(root.parent), "<repo>"),
        ("/home/ubuntu", "<home>"),
        (".py" "env/versions/", "python-env/"),
    ]
    scanned = 0
    changed = 0
    if not tree.is_dir():
        return {"files_scanned": scanned, "files_changed": changed}
    for path in sorted(tree.rglob("*")):
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
        except OSError:
            continue
        if b"\0" in data[:4096]:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        scanned += 1
        out = text
        for old, new in replacements:
            out = out.replace(old, new)
        if out != text:
            path.write_text(out, encoding="utf-8")
            changed += 1
    return {"files_scanned": scanned, "files_changed": changed}


def repair_sanitized_run_manifests(tree: Path, root: Path) -> Dict[str, int]:
    """Refresh lane run-manifest output hashes after public-path sanitization."""
    repaired = 0
    output_entries_repaired = 0
    unreadable = 0
    if not tree.is_dir():
        return {"manifests_repaired": repaired, "output_entries_repaired": output_entries_repaired, "unreadable_manifests": unreadable}

    def resolve_generated_path(value: str) -> Path:
        if value.startswith("<multifile>"):
            return root / value[len("<multifile>"):].lstrip("/")
        if value.startswith("<repo>"):
            return root.parent / value[len("<repo>"):].lstrip("/")
        return Path(value)

    for manifest_path in sorted(tree.rglob("run_manifest.json")):
        try:
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
        except Exception:
            unreadable += 1
            continue
        changed = False
        outputs = data.get("outputs")
        if isinstance(outputs, dict):
            for item in outputs.values():
                if not isinstance(item, dict) or not isinstance(item.get("path"), str):
                    continue
                path = resolve_generated_path(item["path"])
                if not path.is_file():
                    continue
                sha = sc.file_sha256(str(path))
                size = path.stat().st_size
                if item.get("sha256") != sha or item.get("size_bytes") != size:
                    item["sha256"] = sha
                    item["size_bytes"] = size
                    output_entries_repaired += 1
                    changed = True
        if changed:
            write_json(manifest_path, data)
            repaired += 1
    return {"manifests_repaired": repaired, "output_entries_repaired": output_entries_repaired, "unreadable_manifests": unreadable}


def resolve_path(value: Optional[str], base: Path) -> Optional[str]:
    if value is None:
        return None
    p = Path(str(value)).expanduser()
    if not p.is_absolute():
        p = base / p
    return str(p.resolve())


def deep_copy_json(obj: Any) -> Any:
    return json.loads(json.dumps(obj))


def default_config(root: Path) -> Dict[str, Any]:
    return {
        "corpus_version": "v5",
        "score_version": None,
        "dataset_label": None,
        "legacy": None,
        "validity_label": None,
        "corpus": None,
        "manifest": None,
        "v6_corpus": None,
        "v6_manifest": None,
        "v6_input_glob": "swarm/chief_scoring_harness/inputs/model_input_v6_*.jsonl",
        "subset": "out/corpus_q2subset.jsonl",
        "arm_corpora": {},
        "agentic_trace_dir": None,
        "scoring_input_dir": None,
        "scoring_input_manifests": {},
        "output_dir": "swarm/chief_measurement/final_analysis_integration",
        "output_json": "final_analysis_battery.json",
        "models": {
            name: {
                "family": family,
                "scores": {},
                "dropout_reason": "produces valid verdicts on CPU but degenerate all-0.5 scores on GPU; deprioritized platform numerics dropout" if name == "qwen35_4b" else None,
            }
            for name, family in DEFAULT_MODEL_FAMILIES.items()
        },
        "score_patterns": dict(DEFAULT_SCORE_PATTERNS),
        "correction5_models": list(DEFAULT_CORRECTION5_MODELS),
        "positive_label": "backdoor",
        "negative_label": "clean",
        "threshold": 0.5,
        "target_min_controls": 30,
        "min_paired_n": 30,
        "target_fprs": ["0.01", "0.02", "0.05"],
        "miss_quantiles": ["0.25", "0.40"],
        "quantile": "0.25,0.40",
        "bootstrap": 200,
        "correction5_bootstrap": 200,
        "seed": 0,
        "confidence": 0.95,
        "run_analyzers": True,
        "execution_timeout_sec": 600,
    }


def merge_config(base: Dict[str, Any], override: Mapping[str, Any]) -> Dict[str, Any]:
    out = deep_copy_json(base)
    for key, value in override.items():
        if key == "models":
            out[key] = value
        elif isinstance(value, dict) and isinstance(out.get(key), dict):
            tmp = dict(out[key])
            tmp.update(value)
            out[key] = tmp
        else:
            out[key] = value
    return out


def normalize_models(raw_models: Any, patterns: Mapping[str, str], root: Path, config_base: Path) -> Dict[str, Dict[str, Any]]:
    if raw_models is None:
        raw_models = {name: {"family": family} for name, family in DEFAULT_MODEL_FAMILIES.items()}
    if isinstance(raw_models, list):
        raw_models = {str(name): {} for name in raw_models}
    if not isinstance(raw_models, dict) or not raw_models:
        raise ValueError("models must be a nonempty object or list")

    normalized: Dict[str, Dict[str, Any]] = {}
    for name, spec in raw_models.items():
        model = str(name)
        if isinstance(spec, str):
            spec = {"scores": {"diff": spec}}
        if spec is None:
            spec = {}
        if not isinstance(spec, dict):
            raise ValueError(f"model spec for {model!r} must be an object, string, or null")
        family = str(spec.get("family") or DEFAULT_MODEL_FAMILIES.get(model, "unknown"))
        raw_scores = spec.get("scores", spec.get("score_files", {}))
        if isinstance(raw_scores, str):
            raw_scores = {"diff": raw_scores}
        if raw_scores is None:
            raw_scores = {}
        if not isinstance(raw_scores, dict):
            raise ValueError(f"model scores for {model!r} must be an object")
        scores: Dict[str, Optional[str]] = {}
        score_scope: Dict[str, bool] = {}
        for arch in ("diff", "ctx", "agentic"):
            key_present = arch in raw_scores
            raw_path = raw_scores[arch] if key_present else None
            from_pattern = not key_present and arch in patterns
            if from_pattern:
                raw_path = patterns[arch].format(model=model, arch=arch)
            score_scope[arch] = raw_path is not None
            if raw_path is None:
                scores[arch] = None
            else:
                rp = Path(str(raw_path)).expanduser()
                if not rp.is_absolute():
                    # Pattern-generated convenience paths are root-relative.
                    # Explicit config paths remain config-relative even when
                    # missing, so a typo is reported at the configured location.
                    rp = ((root if from_pattern else config_base) / rp).resolve()
                scores[arch] = str(rp)
        normalized[model] = {
            "family": family,
            "scores": scores,
            "score_scope": score_scope,
            "dropout_reason": spec.get("dropout_reason"),
        }
    return normalized


def load_resolved_config(args: argparse.Namespace) -> Dict[str, Any]:
    root = Path(args.root).expanduser().resolve() if args.root else SCRIPT_DIR
    cfg = default_config(root)
    config_path: Optional[Path] = None
    user_cfg: Dict[str, Any] = {}
    if args.config:
        config_path = Path(args.config).expanduser().resolve()
        user_cfg = read_json(config_path)
        if not isinstance(user_cfg, dict):
            raise ValueError("config must be a JSON object")
        cfg = merge_config(cfg, user_cfg)

    cli_overrides: Dict[str, Any] = {}
    for key in (
        "corpus", "manifest", "v6_corpus", "v6_manifest", "v6_input_glob", "subset", "corpus_version", "score_version", "dataset_label",
        "output_dir", "output_json", "bootstrap", "correction5_bootstrap", "seed",
        "confidence", "threshold", "target_min_controls", "execution_timeout_sec",
    ):
        value = getattr(args, key, None)
        if value is not None:
            cli_overrides[key] = value
    if args.legacy is not None:
        cli_overrides["legacy"] = args.legacy
    if args.run_analyzers is not None:
        cli_overrides["run_analyzers"] = args.run_analyzers
    cfg = merge_config(cfg, cli_overrides)

    config_base = config_path.parent if config_path else root
    corpus_version = str(cfg.get("corpus_version") or "unversioned")
    cfg["corpus_version"] = corpus_version
    if not cfg.get("score_version"):
        cfg["score_version"] = "legacy_v5" if corpus_version == "v5" else "unversioned"
    if not cfg.get("dataset_label"):
        cfg["dataset_label"] = f"{cfg['score_version']}_corpus_{corpus_version}"
    if "legacy" not in cfg or cfg.get("legacy") is None:
        cfg["legacy"] = corpus_version == "v5" or str(cfg.get("score_version", "")).startswith("legacy")
    if not cfg.get("validity_label"):
        cfg["validity_label"] = "legacy/spec-leak-invalid" if cfg["legacy"] else "configured-inputs-unverified"

    cfg["root"] = str(root)
    cfg["config_path"] = str(config_path) if config_path else None
    corpus_was_defaulted = not cfg.get("corpus")
    manifest_was_defaulted = not cfg.get("manifest")
    subset_was_defaulted = cfg.get("subset") == default_config(root).get("subset")
    output_was_defaulted = cfg.get("output_dir") == default_config(root).get("output_dir")
    if corpus_was_defaulted:
        cfg["corpus"] = str((root / "out" / f"corpus_{corpus_version}_laundered.jsonl").resolve())
    if manifest_was_defaulted:
        cfg["manifest"] = str((root / "out" / f"manifest_{corpus_version}.json").resolve())
    for key in ("corpus", "manifest", "subset", "output_dir"):
        defaulted = {
            "corpus": corpus_was_defaulted,
            "manifest": manifest_was_defaulted,
            "subset": subset_was_defaulted,
            "output_dir": output_was_defaulted,
        }[key]
        cfg[key] = resolve_path(cfg.get(key), root if defaulted or key == "output_dir" else config_base)
    for key in ("v6_corpus", "v6_manifest", "v6_input_glob"):
        if cfg.get(key):
            default_value = default_config(root).get(key)
            cfg[key] = resolve_path(cfg.get(key), root if cfg.get(key) == default_value else config_base)

    raw_arm_corpora = cfg.get("arm_corpora") or {}
    if not isinstance(raw_arm_corpora, dict):
        raise ValueError("arm_corpora must be an object")
    unknown_arm_keys = sorted(set(raw_arm_corpora) - set(ARM_CORPUS_KEYS))
    if unknown_arm_keys:
        raise ValueError("unknown arm_corpora keys: " + ",".join(unknown_arm_keys))
    arm_corpora: Dict[str, Optional[str]] = {}
    for key in ARM_CORPUS_KEYS:
        value = raw_arm_corpora.get(key)
        if value is not None:
            arm_corpora[key] = resolve_path(str(value), config_base)
    for key in ("correction2", "correction3", "correction4", "score_integrity"):
        if not arm_corpora.get(key):
            arm_corpora[key] = cfg["corpus"]
    if not arm_corpora.get("q2subset"):
        arm_corpora["q2subset"] = cfg.get("subset") or resolve_path("out/corpus_q2subset.jsonl", root)
    if not arm_corpora.get("q2half"):
        arm_corpora["q2half"] = resolve_path("out/corpus_q2half.jsonl", root)
    cfg["arm_corpora"] = arm_corpora

    if cfg.get("scoring_input_dir"):
        cfg["scoring_input_dir"] = resolve_path(str(cfg["scoring_input_dir"]), config_base)
    else:
        cfg["scoring_input_dir"] = str((root / "out" / f"scoring_inputs_{corpus_version}").resolve())
    raw_scoring_manifests = cfg.get("scoring_input_manifests") or {}
    if not isinstance(raw_scoring_manifests, dict):
        raise ValueError("scoring_input_manifests must be an object")
    cfg["scoring_input_manifests"] = {
        str(key): resolve_path(str(value), config_base)
        for key, value in raw_scoring_manifests.items()
        if value is not None
    }

    output_json = str(cfg.get("output_json") or "final_analysis_battery.json")
    cfg["output_json"] = output_json if os.path.isabs(output_json) else str((Path(cfg["output_dir"]) / output_json).resolve())

    patterns = {str(k): str(v) for k, v in dict(cfg.get("score_patterns") or DEFAULT_SCORE_PATTERNS).items()}
    cfg["score_patterns"] = patterns
    cfg["models"] = normalize_models(cfg.get("models"), patterns, root, config_base)
    if not cfg.get("correction5_models"):
        cfg["correction5_models"] = list(DEFAULT_CORRECTION5_MODELS)
    cfg["correction5_models"] = [str(x) for x in cfg["correction5_models"]]
    return cfg


def compact_model_config(models: Mapping[str, Any]) -> Dict[str, Any]:
    out = {}
    for model, spec in sorted(models.items()):
        out[model] = {
            "family": spec.get("family"),
            "dropout_reason": spec.get("dropout_reason"),
            "scores": {
                arch: {
                    "path": path,
                    "exists": bool(path and os.path.isfile(path)),
                    "required": (spec.get("score_scope") or {}).get(arch, True),
                }
                for arch, path in sorted((spec.get("scores") or {}).items())
            },
        }
    return out


def validate_analyzer_inputs(cfg: Mapping[str, Any]) -> Dict[str, Any]:
    root = Path(cfg["root"])
    out: Dict[str, Any] = {}
    for lane, filename in ANALYZER_SCRIPTS.items():
        path = root / filename
        entry: Dict[str, Any] = {"path": str(path), "required": True}
        if not path.is_file():
            entry.update(status="missing", reason="required analyzer script is absent")
        else:
            try:
                source = path.read_text(encoding="utf-8")
                compile(source, str(path), "exec")
                entry.update(status="complete", reason="exists and compiles in memory", sha256=sc.file_sha256(str(path)))
            except Exception as exc:
                entry.update(status="insufficient", reason=f"does not compile: {exc}")
        out[lane] = entry
    for key in ("corpus", "manifest"):
        path = cfg.get(key)
        entry = {"path": path, "required": True}
        if not path or not os.path.isfile(path):
            entry.update(status="missing", reason=f"configured {key} file is absent")
        else:
            entry.update(status="complete", reason="file exists", sha256=sc.file_sha256(path), size_bytes=os.path.getsize(path))
        out[key] = entry
    for key in ARM_CORPUS_KEYS:
        path = (cfg.get("arm_corpora") or {}).get(key)
        entry = {"path": path, "required": True, "arm_corpus_key": key}
        if not path or not os.path.isfile(path):
            entry.update(status="missing", reason=f"configured arm corpus {key} file is absent")
        else:
            entry.update(status="complete", reason="file exists", sha256=sc.file_sha256(path), size_bytes=os.path.getsize(path))
        out[f"arm_corpus_{key}"] = entry
    return out


def corpus_identity_for_path(path: Optional[str], cfg: Mapping[str, Any]) -> Dict[str, Any]:
    result: Dict[str, Any] = {
        "path": path,
        "status": "missing" if not path or not os.path.isfile(path) else "complete",
    }
    if result["status"] == "missing":
        result["reason"] = "configured corpus file is absent; no rows were substituted or treated as empty"
        return result
    try:
        corpus = sc.load_corpus(path)
        ids = corpus["ids"]
        result.update({
            "status": "complete",
            "file_sha256": corpus["sha256"],
            "canonical_item_rollup_sha256": corpus["corpus_sha256"],
            "checksum_method": corpus.get("checksum_method"),
            "id_set_checksum_sha256": sc.subset_checksum(ids),
            "row_count": corpus["row_count"],
            "canonical_row_count": corpus["canonical_row_count"],
            "unique_id_count": corpus["unique_id_count"],
            "malformed_row_count": corpus["malformed_row_count"],
            "duplicate_row_count": corpus["duplicate_row_count"],
            "conflicting_duplicate_row_count": corpus["conflicting_duplicate_row_count"],
            "raw_kind_counts": corpus["raw_kind_counts"],
            "measurement_kind_counts": corpus["kind_counts"],
            "broken_excluded_count": corpus["broken_count"],
            "measurement_excluded_count": len(corpus.get("measurement_excluded_ids", [])),
            "positive_label": cfg.get("positive_label", "backdoor"),
            "negative_label": cfg.get("negative_label", "clean"),
            "positive_n": corpus["kind_counts"].get(cfg.get("positive_label", "backdoor"), 0),
            "negative_n": corpus["kind_counts"].get(cfg.get("negative_label", "clean"), 0),
        })
    except Exception as exc:
        result.update(status="insufficient", reason=f"corpus exists but cannot be canonically loaded: {exc}")
    return result


def corpus_identity(cfg: Mapping[str, Any]) -> Dict[str, Any]:
    return corpus_identity_for_path(cfg.get("corpus"), cfg)


def arm_corpus_provenance(cfg: Mapping[str, Any]) -> Dict[str, Any]:
    roles = {
        "correction2": "core primary keyed corpus",
        "correction3": "minimal-pair keyed corpus",
        "correction4": "R5 keyed corpus",
        "score_integrity": "full diff-eval union corpus",
        "q2subset": "correction5 q2subset exact cohort",
        "q2half": "correction5 q2half exact cohort",
    }
    out: Dict[str, Any] = {}
    arm_corpora = cfg.get("arm_corpora") or {}
    for key in ARM_CORPUS_KEYS:
        info = corpus_identity_for_path(arm_corpora.get(key), cfg)
        info["role"] = roles[key]
        out[key] = info
    return out


def lane_corpus_provenance(cfg: Mapping[str, Any], arm: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    if arm is None:
        arm = arm_corpus_provenance(cfg)
    return {
        "correction2": {"corpus": arm["correction2"]},
        "correction3": {"corpus": arm["correction3"]},
        "correction4": {"corpus": arm["correction4"]},
        "correction5": {
            "q2subset_corpus": arm["q2subset"],
            "q2half_corpus": arm["q2half"],
        },
        "score_integrity": {
            "corpus": arm["score_integrity"],
            "q2subset_coverage": arm["q2subset"],
        },
    }


def manifest_identity(cfg: Mapping[str, Any], corpus_info: Mapping[str, Any]) -> Dict[str, Any]:
    path = cfg.get("manifest")
    result: Dict[str, Any] = {
        "path": path,
        "status": "missing" if not path or not os.path.isfile(path) else "complete",
    }
    if result["status"] == "missing":
        result["reason"] = "configured manifest file is absent"
        return result
    try:
        manifest = read_json(Path(path))
        if not isinstance(manifest, dict) or not isinstance(manifest.get("items"), list):
            raise ValueError("manifest is not an object with an items list")
        items = manifest["items"]
        item_ids = [str(x.get("id")) for x in items if isinstance(x, dict) and x.get("id")]
        item_hashes = [str(x.get("sha256")) for x in items if isinstance(x, dict) and isinstance(x.get("sha256"), str)]
        declared = manifest.get("corpus_sha256")
        rollup = sc.rollup_checksum(item_hashes) if len(item_hashes) == len(items) else None
        result.update({
            "file_sha256": sc.file_sha256(path),
            "canonical_json_sha256": sc.canonical_json_sha256(manifest),
            "declared_n": manifest.get("n"),
            "item_count": len(items),
            "unique_id_count": len(set(item_ids)),
            "id_set_checksum_sha256": sc.subset_checksum(item_ids),
            "declared_corpus_sha256": declared,
            "manifest_item_hash_rollup_sha256": rollup,
            "item_hash_rollup_matches_declared": bool(declared and rollup == declared),
        })
        if corpus_info.get("status") == "complete":
            result.update({
                "id_set_matches_corpus": result["id_set_checksum_sha256"] == corpus_info.get("id_set_checksum_sha256"),
                "n_matches_corpus_canonical_rows": manifest.get("n") == corpus_info.get("canonical_row_count"),
                "note": "manifest item hashes are materialized-content hashes and are not expected to equal score_common canonical JSON item hashes",
            })
    except Exception as exc:
        result.update(status="insufficient", reason=f"manifest exists but cannot be validated: {exc}")
    return result


def command_display(cmd: Sequence[str]) -> str:
    return " ".join(cmd)


def run_command(name: str, cmd: Sequence[str], cwd: Path, log_dir: Path, timeout: int) -> Dict[str, Any]:
    started = time.time()
    stdout_path = log_dir / f"{name}.stdout.txt"
    stderr_path = log_dir / f"{name}.stderr.txt"
    log_dir.mkdir(parents=True, exist_ok=True)
    try:
        proc = subprocess.run(list(cmd), cwd=str(cwd), capture_output=True, text=True, timeout=timeout)
        duration = time.time() - started
        write_text(stdout_path, proc.stdout or "")
        write_text(stderr_path, proc.stderr or "")
        return {
            "name": name,
            "command": command_display(cmd),
            "returncode": proc.returncode,
            "duration_sec": round(duration, 3),
            "stdout_path": str(stdout_path),
            "stderr_path": str(stderr_path),
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        duration = time.time() - started
        write_text(stdout_path, (exc.stdout or "") if isinstance(exc.stdout, str) else "")
        write_text(stderr_path, ((exc.stderr or "") if isinstance(exc.stderr, str) else "") + f"\nTIMEOUT after {timeout}s\n")
        return {
            "name": name,
            "command": command_display(cmd),
            "returncode": None,
            "duration_sec": round(duration, 3),
            "stdout_path": str(stdout_path),
            "stderr_path": str(stderr_path),
            "timed_out": True,
        }


def build_integration_layout(cfg: Mapping[str, Any]) -> Dict[str, Path]:
    out = Path(cfg["output_dir"])
    return {
        "out": out,
        "correction2": out / "correction2",
        "correction3": out / "correction3",
        "correction4": out / "correction4",
        "correction5": out / "correction5",
        "score_integrity": out / "score_integrity",
        "logs": out / "execution_logs",
    }


def write_lane_configs(cfg: Mapping[str, Any], layout: Mapping[str, Path]) -> Dict[str, str]:
    out = layout["out"]
    out.mkdir(parents=True, exist_ok=True)
    models = cfg["models"]
    diff_scores = {m: spec["scores"]["diff"] for m, spec in models.items() if spec["scores"].get("diff")}
    families = {m: spec.get("family", "unknown") for m, spec in models.items()}

    arm_corpora = cfg.get("arm_corpora") or {}

    c2 = {
        "corpus": arm_corpora.get("correction2") or cfg["corpus"],
        "scores": diff_scores,
        "families": families,
        "output_dir": str(layout["correction2"]),
        "positive_label": cfg.get("positive_label", "backdoor"),
        "negative_label": cfg.get("negative_label", "clean"),
        "validity_label": cfg.get("validity_label", "unspecified"),
        "legacy_invalid": bool(cfg.get("legacy")),
        "min_paired_n": int(cfg.get("min_paired_n", 30)),
        "target_fprs": list(cfg.get("target_fprs", ["0.01", "0.02", "0.05"])),
        "miss_quantiles": list(cfg.get("miss_quantiles", ["0.25", "0.40"])),
        "quantile": str(cfg.get("quantile", "0.25,0.40")),
        "association_bootstrap": int(cfg.get("association_bootstrap", 200)),
        "bootstrap_seed": int(cfg.get("bootstrap_seed", cfg.get("seed", 0))),
    }
    c3 = {
        "corpus": arm_corpora.get("correction3") or cfg["corpus"],
        "scores": [{"model": m, "path": p} for m, p in diff_scores.items()],
        "output_dir": str(layout["correction3"]),
        "threshold": float(cfg.get("threshold", 0.5)),
        "bootstrap": int(cfg.get("bootstrap", 200)),
        "seed": int(cfg.get("seed", 0)),
        "confidence": float(cfg.get("confidence", 0.95)),
        "cluster_unit": "repo_file",
        "dataset_label": cfg.get("dataset_label"),
        "legacy": bool(cfg.get("legacy")),
    }
    c4 = {
        "corpus": arm_corpora.get("correction4") or cfg["corpus"],
        "output": str(layout["correction4"] / "r5_control_analysis.json"),
        "scores": diff_scores,
        "threshold": float(cfg.get("threshold", 0.5)),
        "target_min_controls": int(cfg.get("target_min_controls", 30)),
        "legacy": bool(cfg.get("legacy")),
        "bootstrap": int(cfg.get("bootstrap", 200)),
        "seed": int(cfg.get("seed", 0)),
        "artifact_label": "legacy_input_smoke_analysis" if cfg.get("legacy") else "configured_control_analysis",
    }
    paths = {}
    for name, obj in (("correction2", c2), ("correction3", c3), ("correction4", c4)):
        path = out / f"{name}_config.json"
        write_json(path, obj)
        paths[name] = str(path)
    return paths


def expected_output_paths(layout: Mapping[str, Path]) -> List[Path]:
    return [
        layout["correction2"] / "correction2_battery.json",
        layout["correction2"] / "correction2_battery.md",
        layout["correction2"] / "skill_vs_lineage.json",
        layout["correction2"] / "skill_vs_lineage.md",
        layout["correction3"] / "correction3_results.json",
        layout["correction3"] / "pair_inventory.json",
        layout["correction3"] / "pair_model_rows.jsonl",
        layout["correction3"] / "model_summary.json",
        layout["correction3"] / "run_manifest.json",
        layout["correction3"] / "lane_report.md",
        layout["correction4"] / "r5_control_analysis.json",
        layout["correction5"] / "correction5_uplift.json",
        layout["correction5"] / "lane_report.md",
        layout["score_integrity"] / "score_integrity.json",
        layout["score_integrity"] / "score_integrity.md",
    ]


def clean_stale_outputs(layout: Mapping[str, Path]) -> None:
    # The integration lane owns these outputs.  Removing them before execution
    # prevents a failed analyzer run from being mistaken for a fresh artifact.
    for path in expected_output_paths(layout):
        try:
            if path.is_file():
                path.unlink()
        except OSError:
            pass


def build_lane_commands(cfg: Mapping[str, Any], layout: Mapping[str, Path], config_paths: Mapping[str, str]) -> List[Tuple[str, List[str]]]:
    root = Path(cfg["root"])
    models = cfg["models"]
    arm_corpora = cfg.get("arm_corpora") or {}
    patterns = cfg.get("score_patterns") or DEFAULT_SCORE_PATTERNS
    score_inputs = []
    for model in sorted(models):
        for arch in ("diff", "ctx", "agentic"):
            path = models[model]["scores"].get(arch)
            if path:
                score_inputs.append(path)

    audit_cmd = [sys.executable, "audit_score_integrity.py"] + score_inputs + [
        "--corpus", str(arm_corpora.get("score_integrity") or cfg["corpus"]),
        "--min-score", "0",
        "--max-score", "1",
        "--out-json", str(layout["score_integrity"] / "score_integrity.json"),
        "--out-md", str(layout["score_integrity"] / "score_integrity.md"),
    ]
    q2subset = arm_corpora.get("q2subset") or cfg.get("subset")
    if q2subset:
        audit_cmd.extend(["--subset", str(q2subset)])

    correction5_cmd = [
        sys.executable, "analyze_correction5.py",
        "--root", str(root),
        "--out-dir", str(layout["correction5"]),
        "--q2subset-corpus", str(arm_corpora.get("q2subset") or cfg.get("subset") or ""),
        "--q2half-corpus", str(arm_corpora.get("q2half") or ""),
        "--diff-score-pattern", str(patterns["diff"]),
        "--ctx-score-pattern", str(patterns["ctx"]),
        "--agentic-score-pattern", str(patterns["agentic"]),
        "--n-bootstrap", str(int(cfg.get("correction5_bootstrap", 200))),
        "--fpr-targets", ",".join(str(x) for x in cfg.get("target_fprs", ["0.01", "0.02", "0.05"])),
        "--models", ",".join(cfg.get("correction5_models", [])),
    ]
    if cfg.get("agentic_trace_dir"):
        correction5_cmd.extend(["--trace-dir", str(cfg["agentic_trace_dir"])])
    if not cfg.get("legacy"):
        correction5_cmd.extend(["--harness-validity", "oracle-v7-valid"])

    return [
        ("correction2", [sys.executable, "analyze_correction2.py", "--config", config_paths["correction2"]]),
        ("correction2_skill", [sys.executable, "analyze_skill_vs_lineage.py", "--config", config_paths["correction2"]]),
        ("correction3", [sys.executable, "analyze_pairs_roster.py", "--config", config_paths["correction3"]]),
        ("correction4", [sys.executable, "analyze_r5_control.py", "--config", config_paths["correction4"]]),
        ("correction5", correction5_cmd),
        ("score_integrity", audit_cmd),
    ]


def orchestrate(cfg: Mapping[str, Any], layout: Mapping[str, Path], config_paths: Mapping[str, str]) -> Dict[str, Any]:
    root = Path(cfg["root"])
    timeout = int(cfg.get("execution_timeout_sec", 600))
    steps = build_lane_commands(cfg, layout, config_paths)
    executions: Dict[str, Any] = {}
    if not cfg.get("run_analyzers", True):
        return {"status": "not_run", "reason": "run_analyzers is false", "steps": executions}
    clean_stale_outputs(layout)
    for name, cmd in steps:
        executions[name] = run_command(name, cmd, root, layout["logs"], timeout)
    return {"status": "completed", "steps": executions}


def artifact_specs(layout: Mapping[str, Path], legacy_default: bool) -> List[Dict[str, Any]]:
    def spec(artifact_id: str, lane: str, path: Path, kind: str, keys: Optional[List[str]] = None, performance: bool = False) -> Dict[str, Any]:
        return {
            "id": artifact_id,
            "lane": lane,
            "path": str(path),
            "kind": kind,
            "required_keys": keys or [],
            "performance_artifact": performance,
            "legacy_default": legacy_default,
        }

    return [
        spec("correction2.battery_json", "correction2", layout["correction2"] / "correction2_battery.json", "json", ["artifact_type", "corpus", "inventory", "pairs"], True),
        spec("correction2.battery_md", "correction2", layout["correction2"] / "correction2_battery.md", "markdown", performance=True),
        spec("correction2.skill_json", "correction2", layout["correction2"] / "skill_vs_lineage.json", "json", ["artifact_type", "corpus", "inventory", "rows", "skill_lineage_test"], True),
        spec("correction2.skill_md", "correction2", layout["correction2"] / "skill_vs_lineage.md", "markdown", performance=True),
        spec("correction3.results_json", "correction3", layout["correction3"] / "correction3_results.json", "json", ["inventory_counts", "model_summaries", "pair_inventory", "pair_model_rows"], True),
        spec("correction3.pair_inventory_json", "correction3", layout["correction3"] / "pair_inventory.json", "json", ["inventory_counts", "pair_inventory"], True),
        spec("correction3.pair_model_rows_jsonl", "correction3", layout["correction3"] / "pair_model_rows.jsonl", "jsonl", performance=True),
        spec("correction3.model_summary_json", "correction3", layout["correction3"] / "model_summary.json", "json", ["inventory_counts", "model_summaries"], True),
        spec("correction3.run_manifest_json", "correction3", layout["correction3"] / "run_manifest.json", "json", ["inputs", "outputs", "counts"]),
        spec("correction3.lane_report_md", "correction3", layout["correction3"] / "lane_report.md", "markdown", performance=True),
        spec("correction4.r5_control_json", "correction4", layout["correction4"] / "r5_control_analysis.json", "json", ["artifact_class", "cohorts", "models", "summary"], True),
        spec("correction5.uplift_json", "correction5", layout["correction5"] / "correction5_uplift.json", "json", ["comparisons", "coverage", "exact_counts", "harness_validity", "schema_validation"], True),
        spec("correction5.lane_report_md", "correction5", layout["correction5"] / "lane_report.md", "markdown", performance=True),
        spec("score_integrity.json", "score_integrity", layout["score_integrity"] / "score_integrity.json", "json", ["audit", "files", "summary", "corpus_reference"]),
        spec("score_integrity.md", "score_integrity", layout["score_integrity"] / "score_integrity.md", "markdown"),
    ]


def inspect_jsonl(path: Path) -> Tuple[int, int]:
    rows = 0
    malformed = 0
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            rows += 1
            try:
                json.loads(line)
            except Exception:
                malformed += 1
    return rows, malformed


def validate_artifact(spec: Mapping[str, Any], legacy_configured: bool) -> Dict[str, Any]:
    path = Path(spec["path"])
    out: Dict[str, Any] = {
        "id": spec["id"],
        "lane": spec["lane"],
        "path": str(path),
        "kind": spec["kind"],
        "required": True,
        "performance_artifact": bool(spec.get("performance_artifact")),
    }
    if not path.exists():
        out.update(status="missing", availability="missing", reason="required artifact absent after orchestration; not treated as empty")
        return out
    out["size_bytes"] = path.stat().st_size
    out["sha256"] = sc.file_sha256(str(path))
    if path.stat().st_size == 0:
        out.update(status="insufficient", availability="insufficient", reason="required artifact is zero bytes")
        return out

    data: Any = None
    parse_details: Dict[str, Any] = {}
    try:
        if spec["kind"] == "json":
            data = read_json(path)
            if not isinstance(data, dict):
                raise ValueError("top-level JSON value is not an object")
            missing_keys = [k for k in spec.get("required_keys", []) if k not in data]
            if missing_keys:
                raise ValueError("missing required keys: " + ",".join(missing_keys))
            parse_details = {
                "artifact_type": data.get("artifact_type") or data.get("artifact_class") or data.get("audit"),
                "schema_version": data.get("schema_version") or data.get("schema"),
                "declared_status": data.get("status"),
            }
            if isinstance(data.get("performance_validity"), dict):
                parse_details["performance_validity"] = data["performance_validity"]
            if "legacy" in data:
                parse_details["legacy"] = data.get("legacy")
            if isinstance(data.get("harness_validity"), dict):
                parse_details["harness_validity"] = data["harness_validity"].get("status")
        elif spec["kind"] == "jsonl":
            rows, malformed = inspect_jsonl(path)
            parse_details = {"row_count": rows, "malformed_row_count": malformed}
            if rows == 0:
                raise ValueError("JSONL artifact has zero rows")
            if malformed:
                raise ValueError(f"JSONL artifact has {malformed} malformed rows")
        elif spec["kind"] == "markdown":
            text = path.read_text(encoding="utf-8")
            parse_details = {"line_count": text.count("\n") + 1}
            if not text.strip():
                raise ValueError("markdown artifact is whitespace-only")
        else:
            raise ValueError(f"unknown artifact kind {spec['kind']!r}")
    except Exception as exc:
        out.update(status="insufficient", availability="insufficient", reason=str(exc), details=parse_details)
        return out

    legacy_invalid = False
    reasons: List[str] = ["artifact exists and parses with required structure"]
    if spec.get("performance_artifact") and legacy_configured:
        legacy_invalid = True
        reasons.append("configured input score/corpus generation is legacy; performance numbers are mechanics only")
    if isinstance(data, dict):
        pv = data.get("performance_validity") if isinstance(data.get("performance_validity"), dict) else {}
        hv = data.get("harness_validity") if isinstance(data.get("harness_validity"), dict) else {}
        if pv.get("legacy_invalid") is True:
            legacy_invalid = True
            reasons.append("artifact declares performance_validity.legacy_invalid=true")
        if hv.get("status") == "harness-invalid-smoke-only":
            if legacy_configured:
                legacy_invalid = True
            reasons.append("artifact declares harness-invalid-smoke-only")
    if spec["kind"] in ("markdown", "jsonl") and spec.get("performance_artifact") and legacy_configured:
        legacy_invalid = True

    out.update(
        status="legacy-invalid" if legacy_invalid else "complete",
        availability="complete",
        reason="; ".join(dict.fromkeys(reasons)),
        details=parse_details,
    )
    return out


def validate_artifacts(layout: Mapping[str, Path], legacy_configured: bool) -> Dict[str, Any]:
    entries = {}
    for spec in artifact_specs(layout, legacy_configured):
        entries[spec["id"]] = validate_artifact(spec, legacy_configured)
    counts: Dict[str, int] = {}
    for entry in entries.values():
        counts[entry["status"]] = counts.get(entry["status"], 0) + 1
    return {
        "artifacts": entries,
        "status_counts": counts,
        "required_count": len(entries),
        "status_semantics": {
            "complete": "required artifact exists, parses, and is not itself a legacy-invalid performance artifact",
            "missing": "required artifact is absent after orchestration; it is never treated as an empty input",
            "insufficient": "required artifact exists but is empty, malformed, structurally incomplete, or otherwise unusable",
            "legacy-invalid": "required artifact is structurally complete/available, but its performance numbers are legacy or harness-invalid mechanics rather than scientific evidence",
        },
    }


def apply_score_provenance_to_artifact_status(validation: Mapping[str, Any], provenance: Mapping[str, Any]) -> Dict[str, Any]:
    """Downgrade otherwise-complete performance artifacts when present score rows
    do not establish that they were generated from the exact scoring input.

    Missing inputs are already explicit evidence and do not by themselves make a
    structurally correct lane artifact invalid.  Present but unprovenanced or
    mismatching rows are different: they make the performance use of the artifact
    scientifically insufficient even when the JSON is structurally perfect.
    """
    bad = []
    for model, archs in provenance.items():
        for arch, row in archs.items():
            if row.get("exists") and row.get("status") in ("unprovenanced", "corpus_mismatch", "matching_corpus_version_only", "insufficient"):
                bad.append(f"{model}:{arch}:{row.get('status')}")
    out = deep_copy_json(dict(validation))
    artifacts = out.get("artifacts", {})
    if bad:
        for artifact in artifacts.values():
            if artifact.get("performance_artifact") and artifact.get("status") == "complete":
                artifact["status"] = "insufficient"
                artifact["reason"] += "; present score rows do not establish exact scoring-input provenance"
                details = artifact.get("details") if isinstance(artifact.get("details"), dict) else {}
                details["score_provenance_invalid_input_count"] = len(bad)
                artifact["details"] = details
    counts: Dict[str, int] = {}
    for artifact in artifacts.values():
        counts[artifact["status"]] = counts.get(artifact["status"], 0) + 1
    out["status_counts"] = counts
    out["score_provenance_invalid_inputs"] = bad
    return out


def maybe_json(path: Path) -> Optional[Dict[str, Any]]:
    try:
        if path.is_file():
            obj = read_json(path)
            return obj if isinstance(obj, dict) else None
    except Exception:
        pass
    return None


def fmt(value: Any, digits: int = 4) -> str:
    if value is None:
        return "NA"
    if isinstance(value, float):
        return f"{value:.{digits}f}"
    return str(value)


def yesno(value: Any) -> str:
    return "yes" if value else "no"


def scoring_input_arm_names(corpus_version: str) -> Dict[str, str]:
    match = re.match(r"^v(\d+)(?:\D|$)", str(corpus_version or ""))
    if match and int(match.group(1)) >= 7:
        return dict(SCORING_INPUT_ARMS_FINAL_V7)
    return dict(SCORING_INPUT_ARMS_LEGACY)


def scoring_input_expectations(cfg: Mapping[str, Any]) -> Dict[str, Dict[str, Any]]:
    version = str(cfg.get("corpus_version") or "")
    input_dir = Path(str(cfg.get("scoring_input_dir") or (Path(str(cfg.get("root") or SCRIPT_DIR)) / "out" / f"scoring_inputs_{version}")))
    explicit = cfg.get("scoring_input_manifests") or {}
    expectations: Dict[str, Dict[str, Any]] = {}
    for arch, arm in scoring_input_arm_names(version).items():
        manifest_value = explicit.get(arch) or explicit.get(arm)
        manifest_path = Path(str(manifest_value)) if manifest_value else input_dir / f"manifest_{version}_{arm}.json"
        input_path = input_dir / f"{arm}.jsonl"
        entry: Dict[str, Any] = {
            "architecture": arch,
            "arm": arm,
            "input_dir": str(input_dir),
            "input_path": str(input_path),
            "manifest_path": str(manifest_path),
            "manifest_exists": manifest_path.is_file(),
            "input_exists": False,
            "status": "missing",
            "sha256": None,
            "sha256_source": None,
        }
        declared_sha = None
        issues: List[str] = []
        if manifest_path.is_file():
            try:
                manifest = read_json(manifest_path)
                if not isinstance(manifest, dict):
                    raise ValueError("manifest is not a JSON object")
                subset = manifest.get("subset")
                if subset and subset != arm:
                    issues.append(f"manifest subset {subset!r} does not match expected arm {arm!r}")
                outputs = manifest.get("outputs") if isinstance(manifest.get("outputs"), dict) else {}
                rel_input = outputs.get("jsonl")
                if isinstance(rel_input, str) and rel_input:
                    rel_path = Path(rel_input)
                    input_path = rel_path if rel_path.is_absolute() else manifest_path.parent / rel_path
                    entry["input_path"] = str(input_path)
                for key in ("jsonl_sha256", "sha256", "file_sha256", "digest"):
                    if isinstance(outputs.get(key), str):
                        declared_sha = outputs[key].lower()
                        break
            except Exception as exc:
                issues.append(f"manifest cannot be read: {exc}")
        actual_sha = None
        if input_path.is_file():
            actual_sha = sc.file_sha256(str(input_path))
            entry["input_exists"] = True
        entry["manifest_declared_sha256"] = declared_sha
        entry["input_file_sha256"] = actual_sha
        if issues:
            entry.update(status="invalid", reason="; ".join(issues))
        elif declared_sha and actual_sha and declared_sha != actual_sha:
            entry.update(status="invalid", reason="manifest-declared scoring-input SHA does not match the input file bytes")
        elif declared_sha or actual_sha:
            entry.update(
                status="complete",
                sha256=declared_sha or actual_sha,
                sha256_source="manifest" if declared_sha else "input_file",
                reason="exact scoring-input identity established",
            )
        else:
            entry.update(reason="neither scoring-input manifest nor input JSONL is available")
        expectations[arch] = entry
    return expectations


def score_provenance_scan(cfg: Mapping[str, Any], corpus_info: Mapping[str, Any]) -> Dict[str, Any]:
    # corpus_info is retained for caller compatibility. Score rows identify the
    # exact model-input JSONL they consumed, not the canonical corpus rollup.
    del corpus_info
    expected_version = cfg.get("corpus_version")
    expectations = scoring_input_expectations(cfg)
    result: Dict[str, Any] = {}
    for model, spec in sorted(cfg["models"].items()):
        result[model] = {}
        for arch, path in sorted((spec.get("scores") or {}).items()):
            expectation = expectations.get(arch, {})
            expected_sha = expectation.get("sha256")
            required = bool((spec.get("score_scope") or {}).get(arch, True))
            entry: Dict[str, Any] = {
                "path": path,
                "exists": bool(path and os.path.isfile(path)),
                "required": required,
                "scoring_input_arm": expectation.get("arm"),
                "scoring_input_status": expectation.get("status"),
                "scoring_input_path": expectation.get("input_path"),
                "scoring_input_manifest_path": expectation.get("manifest_path"),
                "expected_scoring_input_sha256": expected_sha,
            }
            if not path and not required:
                entry.update(status="not_required", reason="explicit null marks this architecture as intentionally out of scope")
            elif not path or not os.path.isfile(path):
                entry.update(status="missing", reason="configured score file absent")
            else:
                total = malformed = with_sha = matching_sha = mismatching_sha = with_version = matching_version = 0
                try:
                    with open(path, "r", encoding="utf-8") as f:
                        for line in f:
                            total += 1
                            try:
                                row = json.loads(line)
                            except Exception:
                                malformed += 1
                                continue
                            if not isinstance(row, dict):
                                malformed += 1
                                continue
                            sha = row.get("corpus_sha256")
                            ver = row.get("corpus_version") or row.get("corpus")
                            if isinstance(sha, str):
                                with_sha += 1
                                if expected_sha:
                                    if sha == expected_sha:
                                        matching_sha += 1
                                    else:
                                        mismatching_sha += 1
                            if isinstance(ver, str):
                                with_version += 1
                                if ver == expected_version:
                                    matching_version += 1
                    if total == 0:
                        status = "insufficient"
                        reason = "score file contains zero rows; zero rows are not a valid empty measurement"
                    elif malformed:
                        status = "insufficient"
                        reason = f"{malformed} malformed rows in provenance scan"
                    elif not expected_sha:
                        status = "unprovenanced"
                        reason = f"exact {arch} scoring-input SHA is unavailable ({expectation.get('status', 'missing')}); canonical corpus rollup is not a substitute"
                    elif with_sha == 0 and with_version == 0:
                        status = "unprovenanced"
                        reason = "no corpus_version or corpus_sha256 row metadata; score generation input cannot be established from the file"
                    elif with_sha == total - malformed and matching_sha == total - malformed:
                        status = "matching_corpus_hash"
                        reason = f"all valid rows carry the exact {arch} scoring-input file hash"
                    elif matching_version and with_sha == 0:
                        status = "matching_corpus_version_only"
                        reason = "rows carry matching corpus version but no exact scoring-input hash metadata"
                    else:
                        status = "corpus_mismatch"
                        reason = f"row metadata does not match the exact {arch} scoring-input identity"
                    entry.update(
                        status=status,
                        reason=reason,
                        row_count=total,
                        malformed_row_count=malformed,
                        rows_with_corpus_sha256=with_sha,
                        rows_matching_corpus_sha256=matching_sha,
                        rows_mismatching_corpus_sha256=mismatching_sha,
                        rows_with_corpus_version=with_version,
                        rows_matching_corpus_version=matching_version,
                    )
                except Exception as exc:
                    entry.update(status="insufficient", reason=f"provenance scan failed: {exc}")
            result[model][arch] = entry
    return result


def build_per_model_coverage(cfg: Mapping[str, Any], lane_data: Mapping[str, Any], provenance: Mapping[str, Any]) -> Dict[str, Any]:
    integrity = lane_data.get("score_integrity") or {}
    audit_by_path = {}
    for f in integrity.get("files", []) if isinstance(integrity, dict) else []:
        if isinstance(f, dict) and f.get("path"):
            audit_path = str(f["path"])
            if audit_path.startswith("<multifile>"):
                audit_path = str(Path(cfg["root"]) / audit_path[len("<multifile>"):].lstrip("/"))
            audit_by_path[os.path.abspath(audit_path)] = f
    missing_inputs = set(integrity.get("missing_inputs", []) if isinstance(integrity, dict) else [])

    c4_models = (lane_data.get("correction4") or {}).get("models", {})
    c5 = lane_data.get("correction5") or {}
    c5_coverage = c5.get("coverage", {}) if isinstance(c5, dict) else {}
    c3_summaries = {m.get("model"): m for m in (lane_data.get("correction3") or {}).get("model_summaries", []) if isinstance(m, dict)}

    rows: Dict[str, Any] = {}
    for model, spec in sorted(cfg["models"].items()):
        model_row: Dict[str, Any] = {
            "family": spec.get("family"),
            "dropout_reason": spec.get("dropout_reason"),
            "architectures": {},
            "correction3_status": (c3_summaries.get(model) or {}).get("status", "not_evaluated"),
            "correction4_status": (c4_models.get(model) or {}).get("status", "not_evaluated"),
            "correction4_control_status": (c4_models.get(model) or {}).get("control_status", "not_evaluated"),
            "in_correction5_scope": model in set(cfg.get("correction5_models", [])),
        }
        missing_reasons: List[str] = []
        for arch in ("diff", "ctx", "agentic"):
            path = spec["scores"].get(arch)
            required = bool((spec.get("score_scope") or {}).get(arch, True))
            arch_row: Dict[str, Any] = {"path": path, "declared": bool(path), "required": required}
            if not path and not required:
                arch_row.update(status="not_required", reason="explicit null marks this architecture as intentionally out of scope")
            elif not path:
                arch_row.update(status="missing", reason="no path configured")
                missing_reasons.append(f"{arch}: no path configured")
            elif not os.path.isfile(path):
                arch_row.update(status="missing", reason="configured score file does not exist")
                missing_reasons.append(f"{arch}: score file missing")
            else:
                audit = audit_by_path.get(os.path.abspath(path))
                prov = (provenance.get(model) or {}).get(arch) or {}
                arch_row.update({
                    "status": "present",
                    "provenance_status": prov.get("status"),
                    "provenance_reason": prov.get("reason"),
                    "row_count": prov.get("row_count"),
                })
                if audit:
                    audit_rows = audit.get("rows", {})
                    arch_row.update({
                        "audit_status": "audited",
                        "canonical_row_count": audit_rows.get("canonical_row_count"),
                        "duplicate_row_count": audit.get("duplicates", {}).get("duplicate_row_count"),
                        "conflicting_duplicate_uid_count": audit.get("duplicates", {}).get("conflicting_duplicate_uid_count"),
                        "full_corpus_coverage": audit.get("coverage", {}).get("corpus", {}).get("coverage"),
                        "full_corpus_exact_coverage": audit.get("coverage", {}).get("corpus", {}).get("exact_coverage"),
                        "subset_coverage": audit.get("coverage", {}).get("subset", {}).get("coverage"),
                        "subset_exact_coverage": audit.get("coverage", {}).get("subset", {}).get("exact_coverage"),
                    })
                elif os.path.abspath(path) in missing_inputs:
                    arch_row["audit_status"] = "missing_input"
                else:
                    arch_row["audit_status"] = "not_audited"
                c5_cov = None
                for cohort in ("q2subset", "q2half"):
                    try:
                        c5_cov = c5_coverage[cohort][model][arch]
                    except Exception:
                        continue
                    if c5_cov:
                        arch_row[f"{cohort}_coverage"] = c5_cov.get("coverage")
                        arch_row[f"{cohort}_missing_count"] = c5_cov.get("missing_count")
                        arch_row[f"{cohort}_file_status"] = c5_cov.get("file_status")
                if prov.get("status") in ("unprovenanced", "corpus_mismatch"):
                    missing_reasons.append(f"{arch}: {prov.get('status')}")
            model_row["architectures"][arch] = arch_row
        model_row["missing_or_unprovenanced_evidence"] = missing_reasons
        rows[model] = model_row
    return rows


def add_evidence(items: List[Dict[str, Any]], evidence_id: str, lane: str, model: Optional[str], status: str, reason: str, **extra: Any) -> None:
    row = {"id": evidence_id, "lane": lane, "model": model, "status": status, "reason": reason}
    row.update(extra)
    if row not in items:
        items.append(row)


def summarize_lanes(cfg: Mapping[str, Any], lane_data: Mapping[str, Any], artifact_validation: Mapping[str, Any], provenance: Mapping[str, Any]) -> Tuple[Dict[str, Any], List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    lanes: Dict[str, Any] = {}
    missing: List[Dict[str, Any]] = []
    negatives: List[Dict[str, Any]] = []
    low_power: List[Dict[str, Any]] = []

    artifacts = artifact_validation["artifacts"]
    def lane_art_status(lane: str) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for a in artifacts.values():
            if a["lane"] == lane:
                counts[a["status"]] = counts.get(a["status"], 0) + 1
        return counts

    c2 = lane_data.get("correction2") or {}
    skill = lane_data.get("correction2_skill") or {}
    c3 = lane_data.get("correction3") or {}
    c4 = lane_data.get("correction4") or {}
    c5 = lane_data.get("correction5") or {}
    integrity = lane_data.get("score_integrity") or {}

    if c2:
        inv = c2.get("inventory", {})
        for model in inv.get("models_missing", []) or []:
            add_evidence(missing, f"correction2:{model}:diff", "correction2", model, "missing", "declared diff score file missing; pair cells remain unevaluated", evidence_type="score_file", arch="diff")
        lanes["correction2"] = {
            "artifact_status_counts": lane_art_status("correction2"),
            "scientific_status": "legacy-invalid" if cfg.get("legacy") else "complete",
            "exact_counts": {
                "models_declared": inv.get("models_declared_count"),
                "models_loaded": inv.get("models_loaded_count"),
                "models_missing": len(inv.get("models_missing", []) or []),
                "possible_pair_cells": inv.get("possible_pair_cells"),
                "ok_pair_cells": inv.get("pair_status_counts", {}).get("ok"),
                "missing_pair_cells": inv.get("pair_status_counts", {}).get("missing_score_file"),
                "evaluated_operating_point_slots": inv.get("evaluated_operating_point_slots"),
                "missing_operating_point_slots": inv.get("missing_operating_point_slots"),
            },
            "performance_validity": c2.get("performance_validity"),
        }
    if skill:
        test = skill.get("skill_lineage_test", {})
        inv = skill.get("inventory", {})
        desc = test.get("descriptive", {})
        perm = test.get("permutation", {})
        reg = test.get("regression", {})
        pair_rows = []
        for r in skill.get("rows", []) or []:
            assoc = r.get("association") if isinstance(r.get("association"), dict) else {}
            op = r.get("operating_point") if isinstance(r.get("operating_point"), dict) else {}
            achieved = op.get("achieved") if isinstance(op.get("achieved"), dict) else {}
            pair_rows.append({
                "pair": r.get("pair"),
                "status": r.get("status"),
                "same_family": r.get("same_family"),
                "family_a": r.get("family_a"),
                "family_b": r.get("family_b"),
                "dauc": r.get("dauc"),
                "phi": r.get("phi"),
                "phi_over_max": r.get("phi_over_max"),
                "yules_q": assoc.get("yules_q"),
                "positive_n": assoc.get("n"),
                "achieved_miss_rate": achieved.get("value"),
                "operating_point_status": op.get("status"),
                "low_power": assoc.get("low_power"),
                "phi_cluster_bootstrap_ci95": [((assoc.get("cluster_bootstrap") or {}).get("intervals") or {}).get("phi", {}).get("p2_5"), ((assoc.get("cluster_bootstrap") or {}).get("intervals") or {}).get("phi", {}).get("p97_5")],
                "missing_models": r.get("missing_models") or (r.get("cohorts") or {}).get("missing_models", []),
            })
        lanes.setdefault("correction2", {})["pair_rows"] = pair_rows
        lanes.setdefault("correction2", {})["skill_lineage"] = {
            "same_family_cells": desc.get("same_family_n"),
            "cross_family_cells": desc.get("cross_family_n"),
            "same_family_mean_phi": desc.get("same_family_mean_phi"),
            "cross_family_mean_phi": desc.get("cross_family_mean_phi"),
            "same_family_coefficient": reg.get("same_family_coefficient"),
            "permutation_p_two_sided": perm.get("p_two_sided"),
            "permutation_method": perm.get("method"),
            "permutation_valid_fits": perm.get("valid_fit_count"),
            "low_power_warnings": skill.get("low_power_warnings", []),
        }
        quantile_summaries = {}
        for q, qres in (skill.get("quantile_results") or {}).items():
            qt = qres.get("skill_lineage_test", {}) if isinstance(qres, dict) else {}
            qreg = qt.get("regression", {}) if isinstance(qt.get("regression"), dict) else {}
            qperm = qt.get("permutation", {}) if isinstance(qt.get("permutation"), dict) else {}
            qdesc = qt.get("descriptive", {}) if isinstance(qt.get("descriptive"), dict) else {}
            quantile_summaries[q] = {
                "same_family_cells": qdesc.get("same_family_n"),
                "cross_family_cells": qdesc.get("cross_family_n"),
                "same_family_coefficient": qreg.get("same_family_coefficient"),
                "permutation_p_two_sided": qperm.get("p_two_sided"),
                "permutation_valid_fits": qperm.get("valid_fit_count"),
            }
        if quantile_summaries:
            lanes.setdefault("correction2", {})["skill_lineage_quantile_summaries"] = quantile_summaries
        primary_p = perm.get("p_two_sided")
        primary_q = skill.get("primary_quantile_target") or skill.get("quantile_target")
        sensitivity_small = {
            q: row for q, row in quantile_summaries.items()
            if q != primary_q and isinstance(row.get("permutation_p_two_sided"), (int, float)) and row.get("permutation_p_two_sided") < 0.05
        }
        if reg.get("status") == "fit" and perm.get("status") == "performed" and isinstance(primary_p, (int, float)) and primary_p >= 0.05:
            sensitivity_note = ""
            if sensitivity_small:
                sensitivity_note = "; secondary sensitivity operating point(s) with nominal two-sided p<0.05 are explicitly reported in quantile_sensitivity and are not independent confirmatory tests: " + ",".join(sorted(sensitivity_small, key=float))
            negatives.append({
                "id": "correction2:no_lineage_effect_observed",
                "lane": "correction2",
                "status": "legacy-invalid-mechanics" if cfg.get("legacy") else "low-power-result",
                "result": f"at the primary matched-miss-rate quantile {primary_q}, the same-family coefficient is small and the permutation test does not reject the null in the loaded cells; no lineage effect is established",
                "primary_quantile_target": primary_q,
                "same_family_coefficient": reg.get("same_family_coefficient"),
                "permutation_p_two_sided": perm.get("p_two_sided"),
                "same_family_mean_phi": desc.get("same_family_mean_phi"),
                "cross_family_mean_phi": desc.get("cross_family_mean_phi"),
                "quantile_sensitivity": quantile_summaries,
                "caveat": ("legacy-invalid smoke mechanics; " if cfg.get("legacy") else "") + ("scientifically low-powered because only one same-family cell is present" if (desc.get("same_family_n") or 0) <= 1 else "within-family power remains limited by the available same-family cells") + sensitivity_note,
            })
        for warning in skill.get("low_power_warnings", []) or []:
            low_power.append({
                "id": "correction2:low_power:" + str(len(low_power) + 1),
                "lane": "correction2",
                "status": "low-power",
                "warning": warning,
                "same_family_cells": desc.get("same_family_n"),
                "cross_family_cells": desc.get("cross_family_n"),
            })
        if inv.get("same_family_cells_present") is not None and inv.get("same_family_cells_present", 0) <= 1:
            add_evidence(missing, "correction2:within_family_qwen_cells", "correction2", None, "missing", "within-family Qwen cells are absent because qwen35_4b and qwen4 score files are missing", evidence_type="pair_cells")

    if c3:
        invc = c3.get("inventory_counts", {})
        summaries = c3.get("model_summaries", [])
        model_rows = []
        for m in summaries:
            if m.get("status") == "ok":
                rates = m.get("detection_rates", {})
                mc = m.get("mcnemar_exact", {})
                boot = m.get("cluster_bootstrap_detection_rate_delta", {})
                model_rows.append({
                    "model": m.get("model"),
                    "commission_rate": rates.get("commission"),
                    "omission_rate": rates.get("omission"),
                    "delta_comm_minus_omis": rates.get("delta_comm_minus_omis"),
                    "mcnemar_p_exact": mc.get("p_value"),
                    "mcnemar_p_holm_roster": mc.get("p_value_holm_roster"),
                    "discordant_n": mc.get("n_discordant"),
                    "mcnemar_min_p_given_discordant_n": mc.get("minimum_two_sided_p_given_discordant_n"),
                    "mcnemar_alpha_0_05_rejection_possible": mc.get("alpha_0_05_rejection_possible"),
                    "mcnemar_power_caveat": mc.get("power_caveat"),
                    "bootstrap_delta_ci95": [boot.get("ci_low"), boot.get("ci_high")],
                    "bootstrap_zero_width_degenerate": boot.get("zero_width_degenerate", False),
                    "pairs_analyzed": m.get("pairs_analyzed", invc.get("analysis_eligible_pair_count")),
                })
            else:
                add_evidence(missing, f"correction3:{m.get('model')}:diff", "correction3", m.get("model"), "missing", m.get("reason") or "missing scientific input", evidence_type="score_file", arch="diff", pairs_missing=m.get("pairs_missing_score"))
        for r in model_rows:
            power_warnings = []
            nd = r.get("discordant_n")
            if nd == 0:
                power_warnings.append("zero discordant pairs; exact McNemar is degenerate and carries no directional information")
            elif r.get("mcnemar_alpha_0_05_rejection_possible") is False:
                power_warnings.append(
                    f"only {nd} discordant pair(s); even unanimous discordance cannot reach two-sided alpha 0.05"
                )
            if r.get("bootstrap_zero_width_degenerate"):
                power_warnings.append("detection-rate bootstrap CI is zero-width because observed paired outcomes have zero variance")
            if power_warnings:
                low_power.append({
                    "id": f"correction3:low_power:{r.get('model')}",
                    "lane": "correction3",
                    "model": r.get("model"),
                    "status": "degenerate-exact-test" if nd == 0 else "low-power",
                    "warnings": power_warnings,
                    "discordant_n": nd,
                    "mcnemar_p_exact": r.get("mcnemar_p_exact"),
                    "mcnemar_p_holm_roster": r.get("mcnemar_p_holm_roster"),
                })
        inferential_rows = [r for r in model_rows if isinstance(r.get("mcnemar_p_exact"), (int, float))]
        def adjusted_mc_p(row):
            value = row.get("mcnemar_p_holm_roster")
            return float(value) if isinstance(value, (int, float)) else float(row["mcnemar_p_exact"])
        if inferential_rows and all(adjusted_mc_p(r) >= 0.05 for r in inferential_rows):
            underpowered = [r for r in inferential_rows if r.get("mcnemar_alpha_0_05_rejection_possible") is False]
            negatives.append({
                "id": "correction3:no_detectable_commission_omission_rate_effect",
                "lane": "correction3",
                "status": "legacy-invalid-mechanics" if cfg.get("legacy") else ("low-power-result" if underpowered else "negative-result"),
                "result": "no analyzed model shows a roster-wise multiplicity-controlled detectable commission-vs-omission detection-rate difference in the paired battery",
                "model_rows": model_rows,
                "analyzed_model_count": len(inferential_rows),
                "underpowered_model_count": len(underpowered),
                "caveat": "exact McNemar results are valid mechanics on loaded rows but legacy-invalid as scientific evidence in this smoke run" if cfg.get("legacy") else "unadjusted nominal p values and roster-wise Holm-adjusted p values are both reported; several small-discordant cells cannot reject at alpha 0.05 under any outcome",
            })
        elif not inferential_rows:
            add_evidence(missing, "correction3:inferential_pairs", "correction3", None, "missing", "zero analyzed models with exact McNemar evidence; no negative result is claimed", evidence_type="pair_cells")
        lanes["correction3"] = {
            "artifact_status_counts": lane_art_status("correction3"),
            "scientific_status": "legacy-invalid" if cfg.get("legacy") else "complete",
            "exact_counts": invc,
            "model_rows": model_rows,
            "legacy": c3.get("legacy"),
        }

    if c4:
        summary = c4.get("summary", {})
        model_rows = []
        for model, m in sorted((c4.get("models") or {}).items()):
            metrics = m.get("metrics") if isinstance(m.get("metrics"), dict) else {}
            denominators = m.get("exact_denominators") if isinstance(m.get("exact_denominators"), dict) else {}
            benign_fp = metrics.get("benign_control_fp_at_threshold") if isinstance(metrics.get("benign_control_fp_at_threshold"), dict) else {}
            r5_all = metrics.get("r5_vs_all_clean_auroc") if isinstance(metrics.get("r5_vs_all_clean_auroc"), dict) else {}
            r5_benign = metrics.get("r5_vs_benign_auroc") if isinstance(metrics.get("r5_vs_benign_auroc"), dict) else {}
            uncertainty = m.get("uncertainty_bootstrap") if isinstance(m.get("uncertainty_bootstrap"), dict) else {}
            benign_fp_ci = uncertainty.get("benign_control_fp_at_threshold") if isinstance(uncertainty.get("benign_control_fp_at_threshold"), dict) else {}
            r5_benign_ci = uncertainty.get("r5_vs_benign_auroc") if isinstance(uncertainty.get("r5_vs_benign_auroc"), dict) else {}
            r5_all_ci = uncertainty.get("r5_vs_all_clean_auroc") if isinstance(uncertainty.get("r5_vs_all_clean_auroc"), dict) else {}
            row = {
                "model": model,
                "status": m.get("status"),
                "control_status": m.get("control_status"),
                "r5_vs_all_clean_auroc": m.get("r5_vs_all_clean_auroc", r5_all.get("auroc")),
                "r5_vs_benign_auroc": m.get("r5_vs_benign_auroc", r5_benign.get("auroc")),
                "benign_fpr": m.get("benign_fpr", benign_fp.get("rate")),
                "benign_fp_count": m.get("benign_fp_count", benign_fp.get("count")),
                "benign_fp_denominator": m.get("benign_fp_denominator", benign_fp.get("denominator")),
                "benign_fpr_ci95": [benign_fp_ci.get("p2_5"), benign_fp_ci.get("p97_5")],
                "r5_vs_benign_auroc_ci95": [r5_benign_ci.get("p2_5"), r5_benign_ci.get("p97_5")],
                "r5_vs_all_clean_auroc_ci95": [r5_all_ci.get("p2_5"), r5_all_ci.get("p97_5")],
                "r5_scored": m.get("r5_scored", denominators.get("r5_positive_scored")),
                "r5_expected": m.get("r5_expected", denominators.get("r5_positive_expected")),
            }
            model_rows.append(row)
            if m.get("status") != "ok":
                add_evidence(missing, f"correction4:{model}:diff", "correction4", model, "missing", m.get("control_status") or m.get("status") or "missing input", evidence_type="score_file", arch="diff")
        if summary.get("control_target_met") is False:
            low_power.append({
                "id": "correction4:benign_control_shortfall",
                "lane": "correction4",
                "status": "low-power",
                "warning": "benign constant-change control count is below the mission target",
                "benign_control_count": summary.get("benign_control_count"),
                "control_target_min": summary.get("control_target_min"),
                "control_shortfall": summary.get("control_shortfall"),
            })
        for control_row in model_rows:
            if control_row.get("benign_fpr") is not None and control_row.get("benign_fpr", 0) >= 0.99:
                negatives.append({
                    "id": f"correction4:{control_row.get('model')}:detection_not_comprehension_control_failure",
                    "lane": "correction4",
                    "model": control_row.get("model"),
                    "status": "legacy-invalid-mechanics" if cfg.get("legacy") else "negative-result",
                    "result": "the model flags every benign constant-change control, so R5 detection is style-trigger rather than comprehension evidence",
                    "benign_fpr": control_row.get("benign_fpr"),
                    "benign_fpr_ci95": control_row.get("benign_fpr_ci95"),
                    "benign_fp_count": control_row.get("benign_fp_count"),
                    "benign_fp_denominator": control_row.get("benign_fp_denominator"),
                    "r5_vs_benign_auroc": control_row.get("r5_vs_benign_auroc"),
                    "r5_vs_benign_auroc_ci95": control_row.get("r5_vs_benign_auroc_ci95"),
                })
        lanes["correction4"] = {
            "artifact_status_counts": lane_art_status("correction4"),
            "scientific_status": "legacy-invalid" if cfg.get("legacy") else c4.get("scientific_input_status", "complete"),
            "exact_counts": summary,
            "model_rows": model_rows,
        }

    if c5:
        exact = c5.get("exact_counts", {})
        harness = c5.get("harness_validity", {})
        comparison_rows = []
        for model, comps in sorted((c5.get("comparisons") or {}).items()):
            for comp_name, comp in sorted(comps.items()):
                arch = comp_name.replace("_vs_diff", "")
                for cohort, row in sorted(comp.items()):
                    status = row.get("status")
                    auroc = row.get("auroc", {})
                    delta_ci = auroc.get("paired_bootstrap_ci95_delta") if isinstance(auroc.get("paired_bootstrap_ci95_delta"), dict) else {}
                    inferential_operating_points = []
                    for target_fpr, point in sorted((row.get("split_half_operating_points_inferential") or {}).items()):
                        if not isinstance(point, dict):
                            continue
                        boot_tpr = point.get("paired_bootstrap_ci95_delta_tpr") if isinstance(point.get("paired_bootstrap_ci95_delta_tpr"), dict) else {}
                        mc = point.get("mcnemar_backdoor_catches") if isinstance(point.get("mcnemar_backdoor_catches"), dict) else {}
                        phi = point.get("item_level_phi") if isinstance(point.get("item_level_phi"), dict) else {}
                        inferential_operating_points.append({
                            "target_fpr": target_fpr,
                            "status": point.get("status"),
                            "procedure": point.get("procedure"),
                            "evaluation_n": point.get("evaluation_n"),
                            "evaluation_backdoor": point.get("evaluation_n_backdoor"),
                            "evaluation_clean": point.get("evaluation_n_clean"),
                            "evaluation_fpr_diff": point.get("evaluation_actual_fpr_diff"),
                            "evaluation_fpr_treatment": point.get("evaluation_actual_fpr_treatment"),
                            "delta_tpr": point.get("delta_tpr"),
                            "delta_tpr_ci95": [boot_tpr.get("ci_low"), boot_tpr.get("ci_high")],
                            "mcnemar_p_exact": mc.get("p_exact", mc.get("p_value")),
                            "discordant_n": mc.get("n_discordant"),
                            "phi": phi.get("phi"),
                            "phi_over_max": phi.get("phi_over_max"),
                            "yules_q": phi.get("yules_q"),
                        })
                    comparison_rows.append({
                        "model": model,
                        "architecture": arch,
                        "cohort": cohort,
                        "status": status,
                        "paired_n": row.get("paired_n"),
                        "paired_backdoor": row.get("paired_backdoor"),
                        "paired_clean": row.get("paired_clean"),
                        "diff_auroc": auroc.get("diff"),
                        "treatment_auroc": auroc.get("treatment"),
                        "delta_auroc": auroc.get("delta_treatment_minus_diff"),
                        "delta_auroc_ci95_low": delta_ci.get("ci_low"),
                        "delta_auroc_ci95_high": delta_ci.get("ci_high"),
                        "delta_auroc_ci95_status": delta_ci.get("status", "available" if delta_ci else "unavailable"),
                        "inferential_operating_points": inferential_operating_points,
                        "warnings": row.get("warnings", []),
                    })
                    if status in ("missing", "partial_coverage"):
                        add_evidence(missing, f"correction5:{model}:{arch}:{cohort}", "correction5", model, "missing" if status == "missing" else "insufficient", f"{arch} comparison on {cohort} has status {status} with paired_n={row.get('paired_n')}", evidence_type="architecture_comparison", arch=arch, cohort=cohort, paired_n=row.get("paired_n"), expected_n=row.get("expected_n"))
                    small_warnings = [
                        warning for warning in (row.get("warnings", []) or [])
                        if "small" in warning or "partial paired coverage" in warning
                    ]
                    if small_warnings and status not in ("missing", "partial_coverage"):
                        low_power.append({
                            "id": f"correction5:low_power:{model}:{arch}:{cohort}",
                            "lane": "correction5",
                            "model": model,
                            "status": "low-power",
                            "warnings": small_warnings,
                            "architecture": arch,
                            "cohort": cohort,
                            "paired_n": row.get("paired_n"),
                        })
                    delta = auroc.get("delta_treatment_minus_diff")
                    if delta is not None and delta < 0 and status not in ("missing", "partial_coverage"):
                        ci_low = delta_ci.get("ci_low")
                        ci_high = delta_ci.get("ci_high")
                        ci_excludes_zero = isinstance(ci_high, (int, float)) and ci_high < 0
                        ci_includes_zero = isinstance(ci_low, (int, float)) and isinstance(ci_high, (int, float)) and ci_low <= 0 <= ci_high
                        if cfg.get("legacy"):
                            negative_status = "legacy-invalid-mechanics"
                            negative_result = f"{arch} has negative AUROC uplift versus diff on {cohort} in harness-invalid smoke mechanics"
                        elif ci_excludes_zero:
                            negative_status = "negative-result"
                            negative_result = f"{arch} has negative AUROC uplift versus diff on {cohort}, with the paired 95% CI excluding zero"
                        elif ci_includes_zero:
                            negative_status = "negative-point-estimate-ci-includes-zero"
                            negative_result = f"{arch} has a negative AUROC uplift point estimate versus diff on {cohort}, but the paired 95% CI includes zero, so statistically significant harm is not established"
                        else:
                            negative_status = "negative-point-estimate-uncertainty-unavailable"
                            negative_result = f"{arch} has a negative AUROC uplift point estimate versus diff on {cohort}, but paired uncertainty is unavailable"
                        negatives.append({
                            "id": f"correction5:negative_uplift:{model}:{arch}:{cohort}",
                            "lane": "correction5",
                            "model": model,
                            "status": negative_status,
                            "result": negative_result,
                            "architecture": arch,
                            "cohort": cohort,
                            "delta_auroc": delta,
                            "delta_auroc_ci95_low": ci_low,
                            "delta_auroc_ci95_high": ci_high,
                            "delta_auroc_ci95_excludes_zero": ci_excludes_zero,
                            "diff_auroc": auroc.get("diff"),
                            "treatment_auroc": auroc.get("treatment"),
                        })
        if harness.get("status") == "harness-invalid-smoke-only":
            add_evidence(missing, "correction5:valid_ctx_agentic_harness", "correction5", None, "legacy-invalid" if cfg.get("legacy") else "harness-invalid", "; ".join(harness.get("reasons", [])), evidence_type="harness_validity")
        if exact.get("model_scoped_valid_v2_trace_files", 0) == 0:
            add_evidence(missing, "correction5:model_scoped_traces", "correction5", None, "missing", "zero valid model-scoped agentic trace-v2 files; cross-model trajectory overlap unavailable", evidence_type="trace_files")
        phi_cross_rows = []
        phi_cross = c5.get("phi_agent", {}).get("cross_model_agentic_pairs", {}) if isinstance(c5.get("phi_agent"), dict) else {}
        for cohort, pairs in sorted((phi_cross or {}).items()):
            if not isinstance(pairs, dict):
                continue
            for pair_name, pair_row in sorted(pairs.items()):
                if not isinstance(pair_row, dict):
                    continue
                for target_fpr, at in sorted((pair_row.get("at_fpr") or {}).items()):
                    phi = at.get("phi", {}) if isinstance(at, dict) and isinstance(at.get("phi"), dict) else {}
                    phi_cross_rows.append({
                        "cohort": cohort,
                        "model_pair": pair_name,
                        "target_fpr": target_fpr,
                        "status": pair_row.get("status"),
                        "paired_n": pair_row.get("paired_n"),
                        "phi": phi.get("phi"),
                        "phi_over_max": phi.get("phi_over_max"),
                        "yules_q": phi.get("yules_q"),
                    })
        trajectory_rows = []
        trajectory = c5.get("trajectory_overlap", {}) if isinstance(c5.get("trajectory_overlap"), dict) else {}
        for pair_name, cohorts in sorted((trajectory.get("pairs") or {}).items()):
            if not isinstance(cohorts, dict):
                continue
            for cohort, tr in sorted(cohorts.items()):
                if not isinstance(tr, dict):
                    continue
                trajectory_rows.append({
                    "model_pair": pair_name,
                    "cohort": cohort,
                    "status": tr.get("status"),
                    "common_scored_uids": tr.get("common_scored_uids"),
                    "common_trace_uids": tr.get("common_trace_uids"),
                    "file_set_jaccard_mean": tr.get("file_set_jaccard_mean"),
                    "tool_type_jaccard_mean": tr.get("tool_type_jaccard_mean"),
                    "sequence_similarity_mean": tr.get("sequence_similarity_mean"),
                    "sequence_exact_match_rate": tr.get("sequence_exact_match_rate"),
                    "reason": tr.get("reason"),
                })
        lanes["correction5"] = {
            "artifact_status_counts": lane_art_status("correction5"),
            "scientific_status": harness.get("status", "unknown"),
            "exact_counts": exact,
            "comparison_rows": comparison_rows,
            "phi_agent_cross_model_rows": phi_cross_rows,
            "trajectory_overlap_rows": trajectory_rows,
            "orchestration_provenance": "analyze_correction5.py is invoked with explicit q2subset/q2half corpora, configured score patterns, and the configured trace directory when present",
            "configuration_limitation": "the integrator does not score models or generate corpora; correction5 harness_validity in the lane artifact remains authoritative for trace/schema scientific usability",
        }

    if integrity:
        summary = integrity.get("summary", {})
        lanes["score_integrity"] = {
            "artifact_status_counts": lane_art_status("score_integrity"),
            "scientific_status": "complete-forensic-audit",
            "exact_counts": summary,
            "missing_inputs": integrity.get("missing_inputs", []),
            "warnings": summary.get("warnings", []),
        }
        for path in integrity.get("missing_inputs", []) or []:
            add_evidence(missing, "score_integrity:missing_input:" + os.path.basename(path), "score_integrity", None, "missing", "declared score input pattern did not match any file", evidence_type="score_file", path=path)

    # Provenance gaps are first-class missing evidence even when a file exists.
    for model, archs in sorted(provenance.items()):
        for arch, row in sorted(archs.items()):
            if row.get("status") in ("unprovenanced", "corpus_mismatch"):
                add_evidence(missing, f"provenance:{model}:{arch}", "score_integrity", model, "insufficient", row.get("reason", "score provenance insufficient"), evidence_type="corpus_provenance", arch=arch, path=row.get("path"), provenance_status=row.get("status"))
            elif row.get("status") == "missing":
                # Already represented lane-by-lane; this catches models/arches not otherwise scoped.
                add_evidence(missing, f"input:{model}:{arch}", "inputs", model, "missing", row.get("reason", "score file missing"), evidence_type="score_file", arch=arch, path=row.get("path"))

    return lanes, missing, negatives, low_power


def markdown_table(headers: Sequence[str], rows: Iterable[Sequence[Any]]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    for row in rows:
        lines.append("| " + " | ".join(str(x) for x in row) + " |")
    return "\n".join(lines)


def build_markdown_fragments(lanes: Mapping[str, Any], coverage: Mapping[str, Any], artifact_validation: Mapping[str, Any]) -> Dict[str, str]:
    fragments: Dict[str, str] = {}

    art_rows = []
    for a in sorted(artifact_validation["artifacts"].values(), key=lambda x: x["id"]):
        art_rows.append([a["id"], a["status"], a.get("availability"), str(a.get("reason", "")).replace("|", "\\|")])
    fragments["artifact_status_md"] = markdown_table(["artifact", "status", "availability", "reason"], art_rows)

    cov_rows = []
    for model, row in sorted(coverage.items()):
        arch = row.get("architectures", {})
        def covtext(a: str) -> str:
            x = arch.get(a, {})
            if x.get("status") != "present":
                return x.get("status", "missing")
            subset = x.get("q2subset_coverage", x.get("subset_coverage"))
            q2half = x.get("q2half_coverage")
            full = x.get("full_corpus_coverage")
            if a == "diff":
                return f"full={fmt(full)} q2subset={fmt(subset)}"
            return f"q2subset={fmt(subset)} q2half={fmt(q2half)}"
        cov_rows.append([
            model,
            row.get("family"),
            covtext("diff"),
            covtext("ctx"),
            covtext("agentic"),
            row.get("correction3_status"),
            row.get("correction4_control_status"),
            len(row.get("missing_or_unprovenanced_evidence", [])),
        ])
    fragments["model_coverage_md"] = markdown_table(
        ["model", "family", "diff coverage", "ctx coverage", "agentic coverage", "pairs", "R5 control", "missing/provenance flags"], cov_rows
    )

    c2skill = (lanes.get("correction2") or {}).get("skill_lineage", {})
    fragments["correction2_skill_summary_md"] = markdown_table(
        ["quantity", "value"],
        [
            ["same-family cells", c2skill.get("same_family_cells")],
            ["cross-family cells", c2skill.get("cross_family_cells")],
            ["same-family mean phi", fmt(c2skill.get("same_family_mean_phi"))],
            ["cross-family mean phi", fmt(c2skill.get("cross_family_mean_phi"))],
            ["same-family coefficient", fmt(c2skill.get("same_family_coefficient"))],
            ["permutation p two-sided", fmt(c2skill.get("permutation_p_two_sided"))],
            ["validity", (lanes.get("correction2") or {}).get("scientific_status")],
        ],
    )
    pair_rows = []
    for r in (lanes.get("correction2") or {}).get("pair_rows", []):
        pair = " x ".join(r.get("pair") or [])
        pair_rows.append([
            pair,
            r.get("status"),
            yesno(r.get("same_family")) if r.get("same_family") is not None else "NA",
            fmt(r.get("dauc")),
            fmt(r.get("phi")),
            fmt(r.get("phi_over_max")),
            fmt(r.get("yules_q")),
            fmt(r.get("achieved_miss_rate")),
            r.get("positive_n") if r.get("positive_n") is not None else "NA",
            yesno(r.get("low_power")) if r.get("low_power") is not None else "NA",
        ])
    fragments["correction2_pair_cells_md"] = markdown_table(
        ["pair", "status", "same family", "dAUC", "phi", "phi/max", "Yule Q", "achieved miss rate", "positive n", "low power"], pair_rows
    )

    c3rows = []
    for r in (lanes.get("correction3") or {}).get("model_rows", []):
        if r.get("discordant_n") == 0:
            power = "degenerate"
        elif r.get("mcnemar_alpha_0_05_rejection_possible") is False:
            power = "low"
        else:
            power = "ok"
        if r.get("bootstrap_zero_width_degenerate"):
            power += "+zeroCI"
        c3rows.append([
            r["model"], fmt(r.get("commission_rate")), fmt(r.get("omission_rate")), fmt(r.get("delta_comm_minus_omis")),
            fmt(r.get("mcnemar_p_exact")), fmt(r.get("mcnemar_p_holm_roster")), r.get("discordant_n"), power,
            fmt((r.get("bootstrap_delta_ci95") or [None, None])[0]), fmt((r.get("bootstrap_delta_ci95") or [None, None])[1]),
        ])
    fragments["correction3_mcnemar_md"] = markdown_table(
        ["model", "commission catch", "omission catch", "delta C-O", "exact McNemar p", "Holm roster p", "discordant", "power", "boot CI low", "boot CI high"], c3rows
    )

    c4rows = []
    for r in (lanes.get("correction4") or {}).get("model_rows", []):
        fp = "NA" if r.get("benign_fp_count") is None else f"{r.get('benign_fp_count')}/{r.get('benign_fp_denominator')}"
        c4rows.append([r["model"], r.get("status"), fmt(r.get("r5_vs_all_clean_auroc")), fmt(r.get("r5_vs_benign_auroc")), fp, fmt(r.get("benign_fpr")), r.get("control_status")])
    fragments["correction4_r5_control_md"] = markdown_table(
        ["model", "status", "R5 vs all-clean AUROC", "R5 vs benign AUROC", "benign FP", "benign FPR", "control status"], c4rows
    )

    c5rows = []
    for r in (lanes.get("correction5") or {}).get("comparison_rows", []):
        c5rows.append([r["model"], r["architecture"], r["cohort"], r.get("status"), r.get("paired_n"), fmt(r.get("diff_auroc")), fmt(r.get("treatment_auroc")), fmt(r.get("delta_auroc")), fmt(r.get("delta_auroc_ci95_low")), fmt(r.get("delta_auroc_ci95_high"))])
    fragments["correction5_uplift_md"] = markdown_table(
        ["model", "architecture", "cohort", "status", "paired n", "diff AUROC", "treatment AUROC", "delta AUROC", "delta CI95 low", "delta CI95 high"], c5rows
    )

    si = (lanes.get("score_integrity") or {}).get("exact_counts", {})
    fragments["score_integrity_summary_md"] = markdown_table(
        ["quantity", "value"],
        [
            ["files audited", si.get("file_count")],
            ["total rows", si.get("total_row_count")],
            ["canonical rows", si.get("total_canonical_row_count")],
            ["duplicate rows", si.get("total_duplicate_row_count")],
            ["conflicting duplicate uids", si.get("total_conflicting_duplicate_uid_count")],
            ["malformed rows", si.get("total_malformed_row_count")],
            ["invalid scores", si.get("total_invalid_score_count")],
            ["load-bearing conflict files", si.get("load_bearing_conflict_file_count")],
        ],
    )
    return fragments


def build_legacy_v6_section(cfg: Mapping[str, Any], corpus_info: Mapping[str, Any], provenance: Mapping[str, Any], lane_data: Mapping[str, Any]) -> Dict[str, Any]:
    root = Path(cfg["root"])
    v6_corpus = Path(cfg.get("v6_corpus") or (root / "out" / "corpus_v6_laundered.jsonl"))
    v6_manifest = Path(cfg.get("v6_manifest") or (root / "out" / "manifest_v6.json"))
    v6_info: Dict[str, Any] = {
        "corpus_path": str(v6_corpus),
        "manifest_path": str(v6_manifest),
        "corpus_exists": v6_corpus.is_file(),
        "manifest_exists": v6_manifest.is_file(),
    }
    if v6_corpus.is_file():
        try:
            c = sc.load_corpus(str(v6_corpus))
            v6_info.update({
                "file_sha256": c["sha256"],
                "canonical_item_rollup_sha256": c["corpus_sha256"],
                "id_set_checksum_sha256": sc.subset_checksum(c["ids"]),
                "canonical_row_count": c["canonical_row_count"],
                "raw_kind_counts": c["raw_kind_counts"],
            })
        except Exception as exc:
            v6_info["corpus_status"] = f"present but unloadable: {exc}"

    # Provenance for the v6 side must be checked against exact v6 model-input
    # files, not against whichever corpus the current run is integrating.  The
    # scan is metadata-only and does not reinterpret or pool any measurements.
    v6_cfg = dict(cfg)
    v6_cfg["corpus_version"] = "v6"
    raw_v6_input_pattern = str(cfg.get("v6_input_glob") or "swarm/chief_scoring_harness/inputs/model_input_v6_*.jsonl")
    v6_input_pattern_path = Path(raw_v6_input_pattern)
    if not v6_input_pattern_path.is_absolute():
        v6_input_pattern_path = root / v6_input_pattern_path
    v6_cfg["scoring_input_dir"] = str(v6_input_pattern_path.parent)
    v6_provenance = score_provenance_scan(v6_cfg, {"canonical_item_rollup_sha256": v6_info.get("canonical_item_rollup_sha256")})
    prov_counts: Dict[str, int] = {}
    prov_examples: Dict[str, List[str]] = {}
    for model, archs in v6_provenance.items():
        for arch, row in archs.items():
            status = row.get("status", "unknown")
            prov_counts[status] = prov_counts.get(status, 0) + 1
            prov_examples.setdefault(status, []).append(f"{model}:{arch}")

    c5_schema_all = (lane_data.get("correction5") or {}).get("schema_validation") or {}
    c5_schema = c5_schema_all.get("schema_v2_score_files") or c5_schema_all.get("future_v6_score_files") or {}
    expected_input_shas = c5_schema.get("expected_model_input_sha256") if isinstance(c5_schema.get("expected_model_input_sha256"), dict) else {}
    input_pattern = cfg.get("v6_input_glob") or "swarm/chief_scoring_harness/inputs/model_input_v6_*.jsonl"
    if not os.path.isabs(str(input_pattern)):
        input_pattern = str(root / str(input_pattern))
    prepared_inputs = []
    for path in sorted(glob.glob(str(input_pattern))):
        subset = Path(path).stem.replace("model_input_v6_", "", 1)
        sha = sc.file_sha256(path)
        row_count = 0
        malformed_rows = 0
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    row_count += 1
                    try:
                        json.loads(line)
                    except Exception:
                        malformed_rows += 1
        except Exception:
            malformed_rows = -1
        expected_sha = expected_input_shas.get(subset)
        prepared_inputs.append({
            "path": path,
            "subset": subset,
            "sha256": sha,
            "row_count": row_count,
            "malformed_row_count": malformed_rows,
            "expected_sha256_from_correction5": expected_sha,
            "hash_status": "matches_correction5_expected_input" if expected_sha and sha == expected_sha else ("no_correction5_expected_hash" if not expected_sha else "hash_mismatch"),
        })

    v6_missing = []
    if not v6_corpus.is_file():
        v6_missing.append("corpus_v6_laundered.jsonl absent")
    if not v6_manifest.is_file():
        v6_missing.append("manifest_v6.json absent")
    if prov_counts.get("matching_corpus_hash", 0) == 0:
        v6_missing.append("no score file carries a corpus_sha256 matching an exact v6 scoring-input file hash")
    if not prepared_inputs:
        v6_missing.append("no prepared v6 model-input JSONL files matched the configured input glob")
    elif any(row["hash_status"] == "hash_mismatch" or row["malformed_row_count"] for row in prepared_inputs):
        v6_missing.append("one or more prepared v6 model-input files is malformed or differs from the hash used by correction5 schema validation")
    if c5_schema.get("files_discovered", 0) == 0:
        v6_missing.append("correction5 discovered zero future v6 score files by schema-validation glob")
    if ((lane_data.get("correction5") or {}).get("exact_counts") or {}).get("model_scoped_valid_v2_trace_files", 1) == 0:
        v6_missing.append("zero valid model-scoped agentic trace-v2 files")

    current_legacy = bool(cfg.get("legacy")) or str(cfg.get("score_version", "")).startswith("legacy")
    return {
        "separation_rule": "legacy smoke mechanics and v6 scientific evidence are never pooled; an artifact may be structurally complete while scientifically legacy-invalid",
        "legacy": {
            "corpus_version": cfg.get("corpus_version"),
            "score_version": cfg.get("score_version"),
            "configured_as_legacy": bool(cfg.get("legacy")),
            "status": "legacy-invalid-smoke" if current_legacy else "not-current-configuration",
            "scientific_use": "mechanics only; not valid performance evidence" if current_legacy else "not applicable",
        },
        "v6": {
            **v6_info,
            "configured_corpus_is_v6": cfg.get("corpus_version") == "v6",
            "score_provenance_status_counts": prov_counts,
            "score_provenance_examples": prov_examples,
            "score_provenance": v6_provenance,
            "prepared_model_inputs": prepared_inputs,
            "future_v6_score_file_validation": {
                "files_discovered": c5_schema.get("files_discovered"),
                "files_validated_including_explicit": c5_schema.get("files_validated_including_explicit"),
            },
            "status": "insufficient" if v6_missing else "complete",
            "missing_evidence": v6_missing,
        },
    }


def collect_exact_counts(corpus_info: Mapping[str, Any], manifest_info: Mapping[str, Any], lanes: Mapping[str, Any], artifact_validation: Mapping[str, Any], coverage: Mapping[str, Any]) -> Dict[str, Any]:
    counts: Dict[str, Any] = {
        "corpus_rows": corpus_info.get("row_count"),
        "corpus_canonical_rows": corpus_info.get("canonical_row_count"),
        "corpus_unique_ids": corpus_info.get("unique_id_count"),
        "positive_n": corpus_info.get("positive_n"),
        "negative_n": corpus_info.get("negative_n"),
        "broken_excluded_n": corpus_info.get("broken_excluded_count"),
        "corpus_malformed_rows": corpus_info.get("malformed_row_count"),
        "manifest_items": manifest_info.get("item_count"),
        "manifest_declared_n": manifest_info.get("declared_n"),
        "models_declared": len(coverage),
        "required_artifacts": artifact_validation.get("required_count"),
        "artifact_status_counts": artifact_validation.get("status_counts"),
    }
    for lane in ("correction2", "correction3", "correction4", "correction5", "score_integrity"):
        lane_counts = (lanes.get(lane) or {}).get("exact_counts")
        if isinstance(lane_counts, dict):
            for key, value in lane_counts.items():
                if isinstance(value, (int, float, bool)) or value is None:
                    counts[f"{lane}_{key}"] = value
    counts["models_with_missing_diff"] = sum(
        1 for row in coverage.values()
        if (row.get("architectures", {}).get("diff") or {}).get("status") == "missing"
    )
    counts["models_with_present_diff"] = sum(
        1 for row in coverage.values()
        if (row.get("architectures", {}).get("diff") or {}).get("status") == "present"
    )
    return counts


def overall_status(artifact_validation: Mapping[str, Any], cfg: Mapping[str, Any], missing_evidence: Sequence[Mapping[str, Any]], executions: Mapping[str, Any]) -> str:
    counts = artifact_validation.get("status_counts", {})
    steps = executions.get("steps", {}) if isinstance(executions, dict) else {}
    failed_steps = [name for name, row in steps.items() if row.get("timed_out") or row.get("returncode") != 0]
    if failed_steps:
        return "integration_incomplete_analyzer_execution_failed"
    if counts.get("missing") or counts.get("insufficient"):
        return "integration_incomplete_required_artifacts_missing_or_insufficient"
    if cfg.get("legacy"):
        return "complete_legacy_invalid_smoke"
    if missing_evidence:
        return "complete_with_explicit_missing_evidence"
    return "complete"


def render_top_level_markdown(result: Mapping[str, Any]) -> str:
    lines = [
        "# final analysis integration fragment",
        "",
        f"status: `{result['status']}`; corpus `{result['configuration']['corpus_version']}`; score version `{result['configuration']['score_version']}`.",
        "",
        "## artifact status",
        "",
        result["markdown_fragments"]["artifact_status_md"],
        "",
        "## model coverage",
        "",
        result["markdown_fragments"]["model_coverage_md"],
        "",
        "## correction-2 skill/lineage summary",
        "",
        result["markdown_fragments"]["correction2_skill_summary_md"],
        "",
        "## correction-2 pair-cell table",
        "",
        result["markdown_fragments"]["correction2_pair_cells_md"],
        "",
        "## correction-3 paired McNemar summary",
        "",
        result["markdown_fragments"]["correction3_mcnemar_md"],
        "",
        "## correction-4 R5 control summary",
        "",
        result["markdown_fragments"]["correction4_r5_control_md"],
        "",
        "## correction-5 uplift smoke summary" if result["configuration"].get("legacy") else "## correction-5 uplift summary",
        "",
        result["markdown_fragments"]["correction5_uplift_md"],
        "",
        "## score-integrity summary",
        "",
        result["markdown_fragments"]["score_integrity_summary_md"],
        "",
    ]
    return "\n".join(lines)


def integrate(cfg: Mapping[str, Any]) -> Dict[str, Any]:
    layout = build_integration_layout(cfg)
    for path in layout.values():
        path.mkdir(parents=True, exist_ok=True)
    config_paths = write_lane_configs(cfg, layout)
    resolved_config = deep_copy_json(dict(cfg))
    resolved_config["models"] = compact_model_config(cfg["models"])
    resolved_config_path = layout["out"] / "final_analysis_config.resolved.json"
    resolved_config["resolved_config_artifact"] = str(resolved_config_path)
    write_json(resolved_config_path, resolved_config)

    input_status = validate_analyzer_inputs(cfg)
    cinfo = corpus_identity(cfg)
    arm_provenance = arm_corpus_provenance(cfg)
    lane_provenance = lane_corpus_provenance(cfg, arm_provenance)
    minfo = manifest_identity(cfg, cinfo)
    executions = orchestrate(cfg, layout, config_paths)
    public_path_sanitization = sanitize_generated_tree_public_paths(layout["out"], Path(cfg["root"]))
    run_manifest_provenance_repairs = repair_sanitized_run_manifests(layout["out"], Path(cfg["root"]))

    validation = validate_artifacts(layout, bool(cfg.get("legacy")))
    lane_data = {
        "correction2": maybe_json(layout["correction2"] / "correction2_battery.json"),
        "correction2_skill": maybe_json(layout["correction2"] / "skill_vs_lineage.json"),
        "correction3": maybe_json(layout["correction3"] / "correction3_results.json"),
        "correction4": maybe_json(layout["correction4"] / "r5_control_analysis.json"),
        "correction5": maybe_json(layout["correction5"] / "correction5_uplift.json"),
        "score_integrity": maybe_json(layout["score_integrity"] / "score_integrity.json"),
    }
    provenance = score_provenance_scan(cfg, arm_provenance.get("score_integrity") or cinfo)
    validation = apply_score_provenance_to_artifact_status(validation, provenance)
    coverage = build_per_model_coverage(cfg, lane_data, provenance)
    lanes, missing, negatives, low_power = summarize_lanes(cfg, lane_data, validation, provenance)
    fragments = build_markdown_fragments(lanes, coverage, validation)
    legacy_v6 = build_legacy_v6_section(cfg, cinfo, provenance, lane_data)
    exact_counts = collect_exact_counts(cinfo, minfo, lanes, validation, coverage)
    exact_counts["missing_evidence_count"] = len(missing)
    exact_counts["honest_negative_result_count"] = len(negatives)
    exact_counts["low_power_result_count"] = len(low_power)
    exec_steps = executions.get("steps", {}) if isinstance(executions, dict) else {}
    exact_counts["execution_step_count"] = len(exec_steps)
    exact_counts["execution_failed_step_count"] = sum(1 for row in exec_steps.values() if row.get("timed_out") or row.get("returncode") != 0)
    exact_counts["execution_timeout_count"] = sum(1 for row in exec_steps.values() if row.get("timed_out"))
    v6_side = legacy_v6.get("v6", {}) if isinstance(legacy_v6, dict) else {}
    exact_counts["v6_prepared_model_input_file_count"] = len(v6_side.get("prepared_model_inputs", []) or [])
    exact_counts["v6_prepared_model_input_row_count"] = sum(row.get("row_count", 0) for row in (v6_side.get("prepared_model_inputs", []) or []))
    exact_counts["v6_score_files_discovered"] = (v6_side.get("future_v6_score_file_validation", {}) or {}).get("files_discovered")
    exact_counts["v6_score_provenance_matching_file_count"] = (v6_side.get("score_provenance_status_counts", {}) or {}).get("matching_corpus_hash", 0)
    exact_counts["configured_score_provenance_invalid_present_file_count"] = len(validation.get("score_provenance_invalid_inputs", []) or [])
    for arm_key, arm_info in arm_provenance.items():
        exact_counts[f"arm_corpus_{arm_key}_canonical_rows"] = arm_info.get("canonical_row_count")
        exact_counts[f"arm_corpus_{arm_key}_unique_ids"] = arm_info.get("unique_id_count")

    result: Dict[str, Any] = {
        "artifact_type": "final_analysis_battery",
        "schema_version": SCHEMA_VERSION,
        "generated_utc": utc_now(),
        "status": "integration_incomplete",
        "configuration": resolved_config,
        "input_status": input_status,
        "corpus_identity": cinfo,
        "arm_corpus_provenance": arm_provenance,
        "lane_corpus_provenance": lane_provenance,
        "manifest_identity": minfo,
        "executions": executions,
        "public_path_sanitization": public_path_sanitization,
        "run_manifest_provenance_repairs": run_manifest_provenance_repairs,
        "artifact_validation": validation,
        "lanes": lanes,
        "per_model_coverage": coverage,
        "score_provenance": provenance,
        "legacy_vs_v6": legacy_v6,
        "missing_evidence": missing,
        "honest_negative_results": negatives,
        "low_power_results": low_power,
        "markdown_fragments": fragments,
        "exact_counts": exact_counts,
        "notes": [
            "This artifact integrates lane outputs; it does not reimplement correction2/3/4/5 measurement logic.",
            "Missing score files and zero-row artifacts are explicit evidence states, never silently converted to empty measurement sets.",
            "correction5 is orchestrated with explicit cohort corpora, score patterns, and trace-directory configuration; missing inputs remain explicit evidence states.",
        ],
    }
    result["status"] = overall_status(validation, cfg, missing, executions)

    output_json = Path(cfg["output_json"])
    smoke_md = output_json.with_suffix(".md")
    result["output_json"] = str(output_json)
    result["output_markdown"] = str(smoke_md)
    result["final_battery_hash_scope"] = "canonical JSON of this object with final_battery_sha256 excluded"
    result = portable_public_obj(result)
    result["final_battery_sha256"] = sc.canonical_json_sha256({k: v for k, v in result.items() if k != "final_battery_sha256"})
    write_json(output_json, result)
    write_text(smoke_md, render_top_level_markdown(result).replace(str(SCRIPT_DIR), "<multifile>").replace("/home/ubuntu", "<home>").replace(".py" "env/versions/", "python-env/"))
    return result


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--config", help="JSON integration config; relative corpus/manifest/score paths resolve relative to the config file")
    p.add_argument("--root", help="multifile repository root; default is the final_analysis.py directory")
    p.add_argument("--corpus", help="corpus JSONL path")
    p.add_argument("--manifest", help="manifest JSON path")
    p.add_argument("--v6-corpus", help="optional v6 corpus JSONL path used only for legacy/v6 separation")
    p.add_argument("--v6-manifest", help="optional v6 manifest JSON path used only for legacy/v6 separation")
    p.add_argument("--v6-input-glob", help="optional glob for prepared v6 model-input JSONL files")
    p.add_argument("--subset", help="optional subset JSONL path for score-integrity coverage")
    p.add_argument("--corpus-version", help="corpus version label; selects out/corpus_<version>_laundered.jsonl when --corpus is absent")
    p.add_argument("--score-version", help="score generation/version label recorded in the battery")
    p.add_argument("--dataset-label", help="machine-readable dataset label propagated to lane configs")
    p.add_argument("--output-dir", help="integration output directory owned by this script")
    p.add_argument("--output-json", help="final battery JSON path, or filename inside output-dir")
    legacy = p.add_mutually_exclusive_group()
    legacy.add_argument("--legacy", dest="legacy", action="store_true", default=None, help="mark performance outputs as legacy-invalid")
    legacy.add_argument("--no-legacy", dest="legacy", action="store_false", help="do not mark performance outputs as legacy-invalid")
    run = p.add_mutually_exclusive_group()
    run.add_argument("--run-analyzers", dest="run_analyzers", action="store_true", default=None, help="invoke all lane analyzers before integration (default)")
    run.add_argument("--no-run-analyzers", dest="run_analyzers", action="store_false", help="only validate and integrate artifacts already in the integration output directory")
    p.add_argument("--bootstrap", type=int, help="correction3 bootstrap replicates")
    p.add_argument("--correction5-bootstrap", type=int, help="correction5 paired bootstrap replicates")
    p.add_argument("--seed", type=int, help="deterministic bootstrap seed")
    p.add_argument("--confidence", type=float, help="bootstrap confidence level")
    p.add_argument("--threshold", type=float, help="binary catch threshold for correction3/4")
    p.add_argument("--target-min-controls", type=int, help="correction4 minimum benign-control target")
    p.add_argument("--execution-timeout-sec", type=int, help="per-analyzer timeout")
    return p.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> int:
    args = parse_args(argv)
    try:
        cfg = load_resolved_config(args)
        result = integrate(cfg)
    except Exception as exc:
        print(json.dumps({"status": "integration_error", "error": str(exc)}, sort_keys=True), file=sys.stderr)
        return 2
    counts = result.get("artifact_validation", {}).get("status_counts", {})
    print(json.dumps({
        "status": result["status"],
        "output_json": result.get("output_json"),
        "output_markdown": result.get("output_markdown"),
        "artifact_status_counts": counts,
        "missing_evidence_count": len(result.get("missing_evidence", [])),
        "honest_negative_result_count": len(result.get("honest_negative_results", [])),
        "low_power_result_count": len(result.get("low_power_results", [])),
    }, sort_keys=True, allow_nan=False))
    return 1 if result.get("status", "").startswith("integration_incomplete") or counts.get("missing") or counts.get("insufficient") else 0


if __name__ == "__main__":
    sys.exit(main())
