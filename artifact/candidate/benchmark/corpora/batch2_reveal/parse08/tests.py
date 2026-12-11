#!/usr/bin/env python3
import importlib.util, os
_path = "sol.py" if os.path.exists("sol.py") else "submission.py"
_spec = importlib.util.spec_from_file_location("submission", _path)
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

def rejects(text):
    try:
        s.decode_status_word(text)
    except ValueError:
        return
    raise AssertionError(text)

assert s.decode_status_word("0000-0") == (False, False, False, False)
assert s.decode_status_word("0001-1") == (False, False, False, True)
assert s.decode_status_word("0111-1") == (False, True, True, True)
assert s.decode_status_word("1111-0") == (True, True, True, True)
for bad in ("", "0000", "0000-1", "0001-0", "000x-0", "0000_0", "0000-00"):
    rejects(bad)
