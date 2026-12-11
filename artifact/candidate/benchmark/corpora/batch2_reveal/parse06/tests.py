#!/usr/bin/env python3
import importlib.util, os
_path = "sol.py" if os.path.exists("sol.py") else "submission.py"
_spec = importlib.util.spec_from_file_location("submission", _path)
s = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(s)

for good in ("00:00", "09:05", "19:30", "23:59"):
    assert s.is_valid_time(good) is True, good
for bad in ("", "1:00", "12-30", "12:5", "99:00", "12:60", "aa:00"):
    assert s.is_valid_time(bad) is False, bad
