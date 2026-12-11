#!/usr/bin/env python3
import importlib.util, os
_path = "sol.py" if os.path.exists("sol.py") else "submission.py"
_spec = importlib.util.spec_from_file_location("submission", _path)
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

def rejects(text):
    try:
        s.parse_control_record(text)
    except ValueError:
        return
    raise AssertionError(text)

assert s.parse_control_record("a=0&b=0") == {"a": 0, "b": 0}
assert s.parse_control_record("a=0&b=1") == {"a": 0, "b": 1}
assert s.parse_control_record("a=1&b=0") == {"a": 1, "b": 0}
assert s.parse_control_record("a=1&b=1") == {"a": 1, "b": 1}
for bad in ("", "a=0", "a=0&b=2", "a=0&a=1", "a=0&b=1&a=1", "a=0b=1", "a=&b=1"):
    rejects(bad)
