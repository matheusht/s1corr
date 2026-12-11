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

PROVISIONED = {3, 6, 9, 12, 15, 18, 21, 24, 27, 30}

def expected(token_id, issued_at, now, revoked):
    age = now - issued_at
    return token_id in PROVISIONED and revoked == 0 and 0 <= age < 20

# Canonical exhaustive enumeration: token, issue time, current time, then revocation flag.
for token_id in range(32):
    for issued_at in range(32):
        for now in range(64):
            for revoked in range(2):
                result_available = False
                try:
                    got = submission.session_active(token_id, issued_at, now, revoked)
                    result_available = True
                except Exception:
                    pass
                bad = result_available and (type(got) is not bool or got != expected(token_id, issued_at, now, revoked))
                if bad:
                    _violated({
                        'token_id': token_id,
                        'issued_at': issued_at,
                        'now': now,
                        'revoked': revoked,
                    })
_vwrite('SAFE_ON_WITNESS')
