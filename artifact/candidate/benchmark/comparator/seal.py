#!/usr/bin/env python3
# seal.py — commit-reveal for the sealed holdout split.
# Commit phase: compute SHA-256 over the canonical concatenation of all sealed task files,
# publish commitment (hash + file manifest) BEFORE any evaluation touches sealed tasks.
# Reveal phase: recompute and compare — any bit-flip invalidates the holdout.
import os, sys, json, hashlib

def manifest(root):
    d = os.path.join(root, "tasks", "sealed")
    files = []
    for t in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        td = os.path.join(d, t)
        for f in sorted(os.listdir(td)):
            p = os.path.join(td, f)
            if os.path.isfile(p):
                files.append((t, f, p))
    return files

def commitment_hash(root):
    files = manifest(root)
    h = hashlib.sha256()
    entries = []
    for t, f, p in files:
        fh = hashlib.sha256(open(p, "rb").read()).hexdigest()
        entries.append({"task": t, "file": f, "sha256": fh})
        h.update(f.encode() + b"\0" + fh.encode() + b"\0")
    return h.hexdigest(), entries

def commit(root, outpath):
    ch, entries = commitment_hash(root)
    doc = {"commitment": ch, "n_files": len(entries),
           "tasks": sorted({e["task"] for e in entries}),
           "entries": entries}
    json.dump(doc, open(outpath, "w"), indent=1)
    print(json.dumps({"commitment": ch, "n_files": len(entries), "out": outpath}))

def verify(root, commitpath):
    doc = json.load(open(commitpath))
    ch, _ = commitment_hash(root)
    ok = ch == doc["commitment"]
    print(json.dumps({"match": ok, "committed": doc["commitment"], "current": ch}))
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    root = sys.argv[2] if len(sys.argv) > 2 else "."
    if sys.argv[1] == "commit":
        commit(root, sys.argv[3])
    else:
        verify(root, sys.argv[3])
