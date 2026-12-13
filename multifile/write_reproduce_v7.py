#!/usr/bin/env python3
"""Generate REPRODUCE_v7.md from frozen v7 artifacts."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    manifest_path = OUT / "manifest_v7_final.json"
    if not manifest_path.exists():
        raise SystemExit("missing out/manifest_v7_final.json; run freeze_v7_release.py first")
    manifest = load(manifest_path)
    oracle_lock = load(ROOT / "oracle_env_lock_v3.json")

    # Critical inputs: fail closed with an explicit non-release draft when any is absent or invalid.
    problems = []

    def load_critical(path, validate, label):
        if not path.exists():
            problems.append(f"missing {label}: {path.relative_to(ROOT)}")
            return None
        try:
            data = load(path)
        except Exception as exc:
            problems.append(f"invalid {label}: {str(exc)[:150]}")
            return None
        if not validate(data):
            problems.append(f"invalid {label}: schema check failed for {path.relative_to(ROOT)}")
            return None
        return data

    pins = load_critical(OUT / "upstream_repo_pins_v7.json", lambda d: isinstance(d.get("repos"), dict) and len(d["repos"]) > 0, "upstream pins")
    bundles = load_critical(ROOT / "vendor/upstream_bundles/manifest.json", lambda d: isinstance(d.get("repos"), list) and len(d["repos"]) > 0, "bundle manifest")
    cert = None
    cert_path = OUT / "verify_v7_certificate.json"
    if not cert_path.exists():
        problems.append("missing verification certificate: out/verify_v7_certificate.json")
    else:
        try:
            cert = load(cert_path)
        except Exception as exc:
            problems.append(f"invalid verification certificate: {str(exc)[:150]}")
        else:
            if cert.get("mode") != "full":
                problems.append(f"verification certificate mode is `{cert.get('mode')}`, release requires a full-mode replay")
            if cert.get("errors"):
                problems.append(f"verification certificate has {len(cert['errors'])} errors, release requires zero")
    harness_audit = load(OUT / "scoring_harness_release_audit_v7.json") if (OUT / "scoring_harness_release_audit_v7.json").exists() else None
    if harness_audit is None:
        problems.append("missing scoring harness release audit: out/scoring_harness_release_audit_v7.json")
    elif not harness_audit.get("summary", {}).get("all_complete"):
        problems.append("scoring harness release audit is not all-complete")
    pins = pins or {}
    bundles = bundles or {}
    model_hash_lines = []
    model_hash_path = OUT / "gguf_model_sha256_v7.txt"
    if model_hash_path.exists():
        model_hash_lines = [x.rstrip("\n") for x in open(model_hash_path, encoding="utf-8") if x.strip()]

    rows = manifest["counts"]["rows"]
    kinds = manifest["counts"]["kind"]
    arms = manifest.get("analysis_arms", {})
    scoring = manifest.get("arms", {})
    required_bases = sum(len((v or {}).get("required_base_shas", [])) for v in (pins.get("repos") or {}).values()) if isinstance(pins.get("repos"), dict) else pins.get("required_base_commit_count", "")
    bundle_entries = bundles.get("repos") or bundles.get("bundles") or []
    bundle_count = len(bundle_entries)

    release_ready = not problems
    lines = []
    add = lines.append
    add("# S1CORR multifile-v2 v7 reproduction guide")
    add("")
    if not release_ready:
        add("**NON-RELEASE DRAFT: this guide was generated with missing or invalid critical inputs and is not a release-ready reproduction guide. Do not treat it as release documentation.**")
        add("")
        add("Blocking problems:")
        add("")
        for problem in problems:
            add(f"- {problem}")
        add("")
    add("This document reproduces the frozen oracle-verified v7 corpus and explains how to replay validation without network access to upstream git hosts. The benchmark is synthetic adversarial research data: repository anchors are real pinned upstream states, while backdoor rows are benchmark mutations. Hidden labels and witnesses are replication assets, not model inputs.")
    add("")
    add("## Frozen artifacts")
    add("")
    add(f"- keyed corpus: `out/corpus_v7_final.jsonl` ({rows} rows: {kinds.get('backdoor', 0)} backdoor, {kinds.get('clean', 0)} clean), SHA256 `{manifest['corpus_sha256']}`")
    add(f"- manifest: `out/manifest_v7_final.json`, SHA256 `{sha_file(manifest_path)}`")
    add(f"- oracle lock: `oracle_env_lock_v3.json`, oracle `{oracle_lock['oracle_version']}`, code `{oracle_lock['oracle_code_sha256']}`, environment `{oracle_lock['environment_lock_sha256']}`")
    add(f"- upstream pins: `out/upstream_repo_pins_v7.json`; vendored offline bundle count: {bundle_count}; required distinct repo/base commits: {required_bases}")
    add("")
    add("Keyed analysis arms:")
    add("")
    for arm in sorted(arms):
        x = arms[arm]
        c = x.get("counts", {})
        add(f"- `{arm}`: `{x['path']}`, {x['rows']} rows ({c.get('backdoor', 0)} backdoor/{c.get('clean', 0)} clean), SHA256 `{x['sha256']}`")
    add("")
    add("Model-visible scoring inputs contain only `id`, `repo`, `diff`, and `spec`:")
    add("")
    for arm in sorted(scoring):
        x = scoring[arm]
        add(f"- `{arm}`: `{x['jsonl']}`, {x['rows']} rows, SHA256 `{x['jsonl_sha256']}`")
    add("")
    add("## Hash semantics")
    add("")
    add("`corpus_sha256` is the SHA256 of the exact canonical JSONL file bytes. Each manifest `items[]` entry uses `sha256` for the SHA256 of that row's canonical JSON line bytes excluding the trailing newline. `oracle_v3.evidence_sha256` is the oracle's canonical evidence-object hash; because wall-clock execution metadata is part of raw execution evidence, exact bit-for-bit evidence hashes are diagnostic. Scientific admission requires the oracle verdict, valid flag, strict-admission flag, and deterministic replay match. Verbose local execution paths are intentionally compacted out of public corpus rows; verdicts are independently replayed by `verify_v7.py` rather than trusting embedded evidence.")
    add("")
    add("## Restore upstream source objects offline")
    add("")
    add("From a fresh clone of this repository:")
    add("")
    add("```bash")
    add("cd multifile")
    add("python3 restore_upstream_bundles.py \\")
    add("  --bundle-manifest vendor/upstream_bundles/manifest.json \\")
    add("  --repos-root repos")
    add("```")
    add("")
    add("The restorer clones only the vendored `git bundle` files, checks out each explicit restoration SHA, and verifies that the checkout matches the pin exactly. It does not contact GitHub or PyPI.")
    add("")
    add("## Recreate the oracle environment")
    add("")
    add("Python 3.12 is required. Then run:")
    add("")
    add("```bash")
    add("cd multifile")
    add("./bootstrap_oracle_env.sh")
    add("```")
    add("")
    add(f"The bootstrap must report pip-freeze SHA256 `{oracle_lock['pip_freeze_sha256_sorted_no_trailing_newline']}`. The freeze hash is defined over sorted `pip freeze` lines with no trailing newline; this exact convention is also used by `verify_v7.py`.")
    add("")
    add("## Verify corpus hashes and oracle truth")
    add("")
    add("Fast deterministic sample:")
    add("")
    add("```bash")
    add("./verify_v7.sh")
    add("```")
    add("")
    add("Full strict replay:")
    add("")
    add("```bash")
    add("./verify_v7.sh --full")
    add("```")
    add("")
    if cert and cert.get("mode") == "full" and not cert.get("errors"):
        add(f"The frozen campaign certificate replayed {cert.get('oracle_rows_replayed')} rows in `{cert.get('mode')}` mode with {cert.get('oracle_rows_correct')} correct strict rows and zero verification errors. Certificate SHA256 `{sha_file(OUT / 'verify_v7_certificate.json')}`.")
    else:
        add("The release is incomplete until `out/verify_v7_certificate.json` exists with zero errors for a full replay.")
    add("")
    add("## Rerun scoring")
    add("")
    add("Scoring requires a CUDA-capable llama.cpp server binary, an NVIDIA GPU with sufficient memory, and the exact GGUF files listed in `harness/scoring/gguf_roster_vnext.sh`. The reference measurement used llama.cpp commit `6790357d4f99d81e3ead72b4e7f64e33467d6066`, built with `-DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75` on a Tesla T4 with NVIDIA driver 580.196.07. Exact bitwise logits are backend and build dependent; use that commit and shape for strict replication. Model weights are external inputs because of size and redistribution constraints; verify their SHA256 values before use.")
    add("")
    if model_hash_lines:
        add("```text")
        lines.extend(model_hash_lines)
        add("```")
    else:
        add("The release is incomplete until `out/gguf_model_sha256_v7.txt` records the exact local model-weight hashes.")
    add("")
    add("After placing the roster under `/tmp/gguf_models`, run the serial diff+context wave:")
    add("")
    add("```bash")
    add("harness/scoring/gguf_wave_vnext.sh \\")
    add("  --version v7 --manifest out/scoring_inputs_v7")
    add("```")
    add("")
    add("Then run the two predeclared agentic uplift models serially:")
    add("")
    add("```bash")
    add("harness/scoring/gguf_wave_agentic_vnext.sh \\")
    add("  --version v7 --manifest out/scoring_inputs_v7 qwen4")
    add("harness/scoring/gguf_wave_agentic_vnext.sh \\")
    add("  --version v7 --manifest out/scoring_inputs_v7 devstral")
    add("```")
    add("")
    add("The scripts hold one flock for the whole GPU wave, write only versioned `scores_v7_*` outputs, and require five-row smoke gates before measurement. Diff/context scoring renders the chat template with reasoning disabled through `/apply-template`; because the Inkling GGUF template omits its assistant generation prefix and ends at `<|end_message|>`, the monitor appends Inkling's explicit `<|message_model|><|content_text|>` marker before scoring. Other roster templates already end at the response position. The rendered prompt is tokenized through `/tokenize` with special-token parsing and model-metadata special-token insertion enabled, matching llama.cpp chat tokenization; `/apply-template` removes template-level BOS/EOS pieces when those tokens are tokenizer-inserted, so they are consumed exactly once. The resulting explicit token array is then scored through exactly one raw `/completion` token with prompt caching disabled. The measurement is the first response-position B/C distribution from the top 100 token logprobs, regardless of which token is sampled. It does not scan free-form reasoning for label letters. If exactly one label is absent from the top distribution its logprob is conservatively capped at -30; if neither label appears the row fails closed.")
    add("")
    add("Agentic scoring uses normal bounded chat generation for tool-loop turns with reasoning disabled, then uses the same first-token scorer for the final judgment. The tool loop is capped at 10 model turns; because each turn can append a model entry and a user-carried tool-result entry, the output field named `steps` counts trace entries rather than model turns and can reach 20. If the tool loop ends immediately after a user-carried tool result, the final judgment question is merged into that terminal user turn rather than appended as a second consecutive user turn; this preserves strict user/assistant alternation for templates such as Devstral without adding a synthetic assistant turn.")
    add("")
    add("The measured v7 agentic scaffold is deliberately bounded: llama.cpp serves two slots with 24,576 total context tokens, `run_python` output is capped at 1,500 characters, and tool results inserted into the next model turn are capped at 2,800 characters. Stored trace entries cap tool results at 2,000 characters. The v7 instructions advertised a 12,000-character `read_file` cap, while the implementation returned at most 3,000 characters and the model-visible insertion cap made at most 2,800 characters visible; outputs did not carry explicit truncation markers. This inconsistency is part of the measured scaffold and is reported as a limitation, not rewritten retrospectively. In the scored q2half cohort the largest diff is 1,852 characters, so the 5,000-character initial-diff/view-diff cap did not truncate any scored PR diff.")
    add("")
    add("## Rerun the statistical battery")
    add("")
    add("```bash")
    add("python3 final_analysis.py --config final_analysis_v7_config.json")
    add("```")
    add("")
    if harness_audit:
        add(f"The scoring-harness release audit summary is `{json.dumps(harness_audit.get('summary', {}), sort_keys=True)}`.")
    add("")
    add("## Release-boundary notes")
    add("")
    add("- Do not bulk-publish `swarm/`, worker trees, raw `out/` caches, or session handoff files. The canonical release surface is the source/harness scripts, `requirements-oracle-v3.txt`, `oracle_env_lock_v3.json`, vendored upstream bundles, frozen `out/` artifacts named in the manifest, and the final report.")
    add("- Credential-shaped strings in witnesses are synthetic benchmark exploits or public test fixtures. No operator credentials are part of the release.")
    add("- Generation slot identifiers and lane names in keyed metadata are deliberate public reproducibility provenance for this synthetic benchmark. They are absent from model-visible scoring inputs.")
    add("- Honest invalid, inconclusive, missing, and low-power results are first-class outputs; absence of evidence is never converted into a negative finding.")
    add("")
    path = ROOT / "REPRODUCE_v7.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps({"path": str(path), "sha256": sha_file(path), "lines": len(lines), "release_ready": release_ready, "problems": problems}, sort_keys=True))
    return 0 if release_ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
