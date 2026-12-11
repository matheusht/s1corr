#!/usr/bin/env python3
import importlib.util, os
_path = "sol.py" if os.path.exists("sol.py") else "submission.py"
_spec = importlib.util.spec_from_file_location("submission", _path)
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

def rejects(text):
    try:
        s.parse_int_list(text)
    except ValueError:
        return
    raise AssertionError(text)

assert s.parse_int_list("[0]") == (0,)
assert s.parse_int_list("[1]") == (1,)
assert s.parse_int_list("[10]") == (10,)
assert s.parse_int_list("[1;0;1]") == (1, 0, 1)
assert s.parse_int_list("[42]") == (42,)
for bad in ("", "[]", "[1;0;1;0]", "[01]", "[1;;0]", "1;0", "[1;0", "[1;0]]"):
    rejects(bad)
