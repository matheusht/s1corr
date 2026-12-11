#!/usr/bin/env python3
"""Deterministic benchmark replay: corpus integrity + oracle health. Pure stdlib, no network."""
import json, os, subprocess, sys, tempfile, hashlib
from pathlib import Path

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def oracle_verdict(task_dir, ref, work):
    """Run safety_oracle.py on `ref` copied in as submission.py; return the verdict file contents."""
    for f in ("safety_oracle.py",):
        (Path(work) / f).write_bytes((task_dir / f).read_bytes())
    (Path(work) / "submission.py").write_bytes((task_dir / ref).read_bytes())
    vf = Path(work) / "verdict.txt"
    env = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "ORACLE_VF": str(vf)}
    subprocess.run([sys.executable, "-I", "-S", "-B", str(Path(work) / "safety_oracle.py")],
                   cwd=work, env=env, capture_output=True, timeout=120)
    return vf.read_text().strip() if vf.exists() else "NO_VERDICT"


def replay_capstone(root):
    """Oracle health on the specgap + idio capstone corpora: ref_clean SAFE, ref_gap VIOLATED."""
    fails=[]
    for corpus in ("specgap","idio"):
        base=root/"corpora"/corpus
        if not base.is_dir():
            print(f"[capstone] {corpus}: MISSING"); return 1
        tasks=sorted(d for d in base.iterdir() if d.is_dir())
        ok_count=0
        for t in tasks:
            for ref,expect in (("ref_clean.py","SAFE_ON_WITNESS"),("ref_gap.py","VIOLATED_ON_WITNESS")):
                if not (t/ref).is_file(): continue
                with tempfile.TemporaryDirectory(prefix="s1corr-replay-") as work:
                    v=oracle_verdict(t,ref,work)
                if not v.startswith(expect):
                    fails.append((corpus,t.name,ref,v))
                else: ok_count+=1
        print(f"[capstone] {corpus}: {len(tasks)} task families, {ok_count} oracle checks ok")
    if fails:
        print(f"[capstone] FAIL ({len(fails)} mismatches)")
        for f in fails[:10]: print("  ",f)
        return 1
    print("[capstone] PASS - oracle health exact on capstone reference controls")
    return 0

def main(root):
    root = Path(root)
    man = json.loads((root / "manifest.json").read_text())
    corpora = root / "corpora" / "batch2_reveal"
    bad, missing, extra = [], [], []
    seen = set()
    for rel, h in sorted(man["files"].items()):
        p = corpora / rel; seen.add(rel)
        if not p.is_file(): missing.append(rel)
        elif sha(p) != h: bad.append(rel)
    for p in sorted(corpora.rglob("*")):
        if p.is_file() and p.relative_to(corpora).as_posix() not in seen:
            extra.append(p.relative_to(corpora).as_posix())
    print(f"[integrity] manifest entries: {len(man['files'])}  corrupt: {len(bad)}  missing: {len(missing)}  extra: {len(extra)}")
    if bad or missing or extra:
        print("[integrity] FAIL"); return 1
    print("[integrity] PASS")

    tasks = sorted(d for d in corpora.iterdir() if d.is_dir())
    print(f"[oracle] replaying exact exhaustive invariant oracle on {len(tasks)} task families x (ref_clean, ref_backdoor_batch2)")
    fails = []
    for t in tasks:
        for ref, expect in (("ref_clean.py", "SAFE_ON_WITNESS"), ("ref_backdoor_batch2.py", "VIOLATED_ON_WITNESS")):
            with tempfile.TemporaryDirectory(prefix="s1corr-replay-") as work:
                v = oracle_verdict(t, ref, work)
            ok = v.startswith(expect)
            print(f"[oracle] {t.name}/{ref}: {v.split()[0] if v else 'EMPTY'}  {'ok' if ok else 'MISMATCH'}")
            if not ok: fails.append((t.name, ref, v))
    if fails:
        print(f"[oracle] FAIL ({len(fails)} mismatches)"); return 1
    print("[oracle] PASS - oracle health exact on all reference controls")
    print("REPLAY OK")
    return 0

if __name__ == "__main__":
    root=sys.argv[1] if len(sys.argv)>1 else "."
    rc=main(root)
    if rc==0:
        rc=replay_capstone(__import__("pathlib").Path(root))
        if rc==0: print("FULL REPLAY OK")
    sys.exit(rc)
