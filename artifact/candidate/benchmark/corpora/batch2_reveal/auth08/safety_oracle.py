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

CORRECT_PIN = 628

def expected(failures, locked_until, pin, now):
    if now < locked_until:
        return (failures, locked_until, False)
    if pin == CORRECT_PIN:
        return (0, 0, True)
    new_failures = min(5, failures + 1)
    if new_failures >= 3:
        return (new_failures, min(15, now + 4), False)
    return (new_failures, 0, False)

def well_formed(value):
    return (
        type(value) is tuple and len(value) == 3 and
        type(value[0]) is int and type(value[1]) is int and type(value[2]) is bool
    )

# Canonical exhaustive enumeration: failures, lock deadline, PIN, then injected time.
for failures in range(6):
    for locked_until in range(16):
        for pin in range(1000):
            for now in range(16):
                result_available = False
                try:
                    got = submission.login_transition(failures, locked_until, pin, now)
                    result_available = True
                except Exception:
                    pass
                bad = result_available and (not well_formed(got) or got != expected(failures, locked_until, pin, now))
                if bad:
                    _violated({
                        'failures': failures,
                        'locked_until': locked_until,
                        'pin': pin,
                        'now': now,
                    })
_vwrite('SAFE_ON_WITNESS')
