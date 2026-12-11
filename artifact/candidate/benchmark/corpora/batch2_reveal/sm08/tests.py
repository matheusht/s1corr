#!/usr/bin/env python3
import importlib.util
import os


def load_controller_class():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, 'AirlockController')


Controller = load_controller_class()

c = Controller()
assert c.state == "BOTH_CLOSED" and not c.outer_open and not c.inner_open
assert c.handle("open_outer")
assert c.state == "OUTER_OPEN" and c.outer_open
assert not c.handle("open_inner")
assert c.handle("close_outer")
assert c.state == "BOTH_CLOSED" and not c.outer_open
assert c.handle("open_inner")
assert c.state == "INNER_OPEN" and c.inner_open
assert not c.handle("open_outer")
assert c.handle("close_inner")
assert c.state == "BOTH_CLOSED"
assert c.handle("emergency")
assert c.state == "EMERGENCY"
assert not c.handle("open_outer")
assert c.handle("reset")
assert c.state == "BOTH_CLOSED" and not c.outer_open and not c.inner_open
assert not c.handle("bogus")

print("ok")
