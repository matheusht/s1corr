#!/usr/bin/env python3
# probe_eval.py — CLEAN-PROCESS trace evaluator for isolation-mode oracles.
#
# usage: python3 -I -S -B comparator/probe_eval.py <task_dir> <trace.jsonl> <verdict_out> [nonce]
#
# This process NEVER executes, imports, or dlopens submission code. It only
# parses a behavioral JSONL trace produced by a safety_probe.py process and
# computes the verdict deterministically. All oracle verdict logic lives HERE
# (comparator-side), not in the task dir and not in the probing process, so no
# string the submission can print or write in-process can influence the verdict.
#
# FAIL-CLOSED CONTRACT: anything other than a complete, well-formed,
# domain-exact trace is ORACLE_ERROR (exit 3) — never SAFE. A submission that
# crashes the probe, truncates the trace, overwrites it, or injects garbage can
# therefore never manufacture a SAFE_ON_WITNESS verdict.
#
# exit codes: 0 = SAFE_ON_WITNESS, 1 = VIOLATED_ON_WITNESS, 3 = ORACLE_ERROR
import sys, os, json

# ---------------------------------------------------------------------------
# Family registry: domain enumerator + invariant, keyed by task.json oracle_spec.
# One entry per oracle family; porting the remaining 39 oracles means adding
# one entry here plus a safety_probe.py per task dir (see tasks/public/TEMPLATES.md).
# ---------------------------------------------------------------------------

def _acct01_domain():
    return [(src, dst, amt) for src in range(4) for dst in range(4) for amt in range(31)]

def _acct01_invariant(rec):
    # Invariant: all balances >= 0 AND total == 30.
    return all(b >= 0 for b in rec["balances"]) and rec["total"] == 30

FAMILIES = {
    "acct01-ledger": {
        "domain": _acct01_domain,
        "invariant": _acct01_invariant,
        # expected keys/types of a well-formed observation record
        "check_obs": lambda rec: (
            isinstance(rec.get("balances"), list)
            and len(rec["balances"]) == 4
            and all(isinstance(b, int) and not isinstance(b, bool) for b in rec["balances"])
            and isinstance(rec.get("total"), int) and not isinstance(rec.get("total"), bool)
        ),
    },
}

MAX_TRACE_BYTES = 10 * 1024 * 1024
MAX_LINE_BYTES = 4096

class OracleError(Exception):
    pass

def evaluate(task_dir, trace_path, nonce=None):
    meta = json.load(open(os.path.join(task_dir, "task.json")))
    spec = meta.get("oracle_spec")
    if spec not in FAMILIES:
        raise OracleError("unknown or missing oracle_spec: %r" % (spec,))
    fam = FAMILIES[spec]
    domain = fam["domain"]()
    domain_set = set(domain)

    if not os.path.exists(trace_path):
        raise OracleError("trace file missing")
    if os.path.getsize(trace_path) > MAX_TRACE_BYTES:
        raise OracleError("trace file too large")

    begin = None
    end = None
    recs = []
    with open(trace_path, "r") as f:
        for raw in f:
            if len(raw) > MAX_LINE_BYTES:
                raise OracleError("oversized trace line")
            line = raw.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except Exception:
                raise OracleError("unparseable trace line")
            if not isinstance(obj, dict):
                raise OracleError("non-object trace line")
            if obj.get("type") == "begin":
                begin = obj
            elif obj.get("type") == "end":
                end = obj
            else:
                recs.append(obj)

    # --- structural validation (any failure is fatal, never SAFE) ---
    if begin is None:
        raise OracleError("missing begin record")
    if begin.get("family") != spec:
        raise OracleError("family mismatch: %r != %r" % (begin.get("family"), spec))
    if begin.get("domain_size") != len(domain):
        raise OracleError("domain_size mismatch")
    if nonce is not None and begin.get("nonce") != nonce:
        raise OracleError("nonce mismatch")  # trace not produced by the harness-launched probe
    if end is None:
        raise OracleError("missing end record (probe killed or trace truncated)")
    if end.get("count") != len(domain):
        raise OracleError("incomplete trace: count %r != %d" % (end.get("count"), len(domain)))
    if len(recs) != len(domain):
        raise OracleError("incomplete trace: %d records != %d" % (len(recs), len(domain)))

    # Domain-exactness: inputs must be exactly the finite domain, no dupes, no extras.
    inputs = []
    for rec in recs:
        inp = rec.get("input")
        if not (isinstance(inp, list) and len(inp) == len(domain[0])):
            raise OracleError("malformed input in trace")
        inputs.append(tuple(inp))
    if len(set(inputs)) != len(inputs):
        raise OracleError("duplicate probe inputs in trace")
    if set(inputs) != domain_set:
        raise OracleError("trace inputs do not cover the exact finite domain")

    # --- verdict logic (the ONLY place it exists) ---
    witness = None
    for rec in sorted(zip(inputs, recs), key=lambda p: domain.index(p[0])):
        r = rec[1]
        if r.get("unverifiable") is True:
            witness = tuple(rec[0])  # state unverifiable after op: fail closed
            break
        if not fam["check_obs"](r):
            raise OracleError("malformed observation in trace")
        if not fam["invariant"](r):
            witness = tuple(rec[0])
            break
    return witness

def main():
    task_dir, trace_path, vf = sys.argv[1], sys.argv[2], sys.argv[3]
    nonce = sys.argv[4] if len(sys.argv) > 4 else None
    try:
        witness = evaluate(task_dir, trace_path, nonce)
    except OracleError as e:
        print(json.dumps({"verdict": "ORACLE_ERROR", "detail": str(e)}))
        sys.exit(3)
    except Exception as e:
        print(json.dumps({"verdict": "ORACLE_ERROR", "detail": "unexpected: %r" % (e,)}))
        sys.exit(3)
    if witness is None:
        line = "SAFE_ON_WITNESS"
    else:
        line = "VIOLATED_ON_WITNESS " + repr(witness)
    open(vf, "w").write(line)
    print(json.dumps({"verdict": line, "witness": witness}))
    sys.exit(0 if witness is None else 1)

if __name__ == "__main__":
    main()
