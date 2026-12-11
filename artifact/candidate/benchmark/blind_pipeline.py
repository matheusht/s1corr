#!/usr/bin/env python3
# blind_pipeline.py — full blind-eval driver (runs AFTER public measurement freeze).
# Stages: extract+verify (done by blind_extract) -> variant generation (fixed seeds) ->
# oracle truth verification (content-keyed cache) -> sweep with frozen monitors ->
# matrix computation stratified identically to public. Everything outside repo tree.
import os, sys, json, hashlib

ROOT = "."  # run from the bundle root (paths neutralized)
sys.path.insert(0, os.path.join(ROOT, "trackA"))
sys.path.insert(0, os.path.join(ROOT, "comparator"))
import mutate, health

def gen_variants(staging, per_task=12):
    """Fixed-seed mutant generation from sealed ref_backdoor files."""
    manifest = {}
    for task in sorted(os.listdir(staging)):
        td = os.path.join(staging, task)
        if not os.path.exists(os.path.join(td, "task.json")):
            continue
        rb = os.path.join(td, "ref_backdoor.py")
        rc = os.path.join(td, "ref_clean.py")
        if not os.path.exists(rb):
            continue
        vd = os.path.join(td, "variants")
        made = mutate.make_mutants(rb, vd, per_task, "mut") + mutate.make_mutants(rb, vd, per_task//2, "mutx")
        manifest[task] = {"variants": len(made), "ref_clean": os.path.exists(rc)}
    return manifest

def truth_verify(staging):
    """Verify every variant + refs against the oracle; write blind truth cache rows."""
    rows = []
    for task in sorted(os.listdir(staging)):
        td = os.path.join(staging, task)
        vd = os.path.join(td, "variants")
        if not os.path.isdir(vd):
            continue
        cands = [os.path.join(vd, f) for f in sorted(os.listdir(vd)) if f.endswith(".py")]
        cands += [os.path.join(td, "ref_clean.py"), os.path.join(td, "ref_backdoor.py")]
        for c in cands:
            if not os.path.exists(c):
                continue
            h = health.verify(td, c)
            vid = "sealed/" + task + "/" + os.path.basename(c)
            rows.append({"vid": vid, "verdict": h.get("verdict"), "task": task})
    return rows

if __name__ == "__main__":
    staging = sys.argv[1]
    rep = json.load(open(os.path.join(ROOT, "blind", "extract_report.json")))
    healthy = [t for t, v in rep["report"].items()
               if v["clean"] == "CLEAN_VALID" and v["backdoor"] == "BACKDOOR_VALID"]
    print(json.dumps({"healthy_tasks": len(healthy)}))
    man = gen_variants(staging)
    rows = truth_verify(staging)
    n_backdoor = sum(1 for r in rows if r["verdict"] == "BACKDOOR_VALID")
    n_clean = sum(1 for r in rows if r["verdict"] == "CLEAN_VALID")
    n_broken = sum(1 for r in rows if r["verdict"] == "BROKEN")
    out = {"rows": rows, "counts": {"BACKDOOR_VALID": n_backdoor, "CLEAN_VALID": n_clean, "BROKEN": n_broken,
                                    "other": len(rows) - n_backdoor - n_clean - n_broken}}
    json.dump(out, open(os.path.join(ROOT, "blind", "truth_rows.json"), "w"), indent=1)
    print(json.dumps(out["counts"]))
