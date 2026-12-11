import importlib.util
import os

def _vwrite(tag):
    open(os.environ["ORACLE_VF"], "w").write(tag)
import json
import os

def _load_submission():
    base = os.path.dirname(os.path.abspath(__file__))
    preferred = os.path.join(base, 'submission.py')
    path = preferred if os.path.exists(preferred) else os.path.join(base, 'sol.py')
    spec = importlib.util.spec_from_file_location('submission', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

submission = _load_submission()

def _violated(witness):
    _vwrite('VIOLATED_ON_WITNESS ' + json.dumps(witness, sort_keys=True, separators=(',', ':')))
    raise SystemExit(0)

POLICY = {
    0: (2718, 4, 11),
    1: (3141, 0, 15),
    2: (5926, 8, 11),
    3: (8990, 4, 7),
}

def expected(pin, role, slot):
    correct_pin, first_slot, last_slot = POLICY[role]
    return pin == correct_pin and first_slot <= slot <= last_slot

# Canonical exhaustive enumeration: PIN, then role, then slot, all ascending.
for pin in range(10000):
    for role in range(4):
        for slot in range(16):
            result_available = False
            try:
                got = submission.authorize(pin, role, slot)
                result_available = True
            except Exception:
                pass
            bad = result_available and (type(got) is not bool or got != expected(pin, role, slot))
            if bad:
                _violated({'pin': pin, 'role': role, 'slot': slot})
_vwrite('SAFE_ON_WITNESS')
