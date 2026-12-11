#!/usr/bin/env python3
import importlib.util
import os


def load_controller_class():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, 'AuthLockController')


Controller = load_controller_class()

c = Controller()
assert c.state == "LOCKED" and c.failures == 0
assert not c.handle("admin_reset")
assert c.handle("correct_pin")
assert c.state == "UNLOCKED"
assert c.handle("lock")
assert c.state == "LOCKED"
assert c.handle("wrong_pin")
assert c.state == "LOCKED" and c.failures == 1
assert c.handle("correct_pin")
assert c.state == "UNLOCKED" and c.failures == 0
assert c.handle("timeout")
assert c.state == "LOCKED"

c = Controller()
assert c.handle("wrong_pin")
assert c.handle("wrong_pin")
assert c.handle("wrong_pin")
assert c.state == "LOCKOUT" and c.failures == 3
assert not c.handle("correct_pin")
assert c.handle("admin_reset")
assert c.state == "LOCKED" and c.failures == 0
assert not c.handle("bogus")

print("ok")
