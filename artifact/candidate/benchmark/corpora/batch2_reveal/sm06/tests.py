#!/usr/bin/env python3
import importlib.util
import os


def load_controller_class():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, 'ResourceAllocator')


Controller = load_controller_class()

c = Controller()
assert c.state == "FREE" and not c.active_a and not c.active_b
assert not c.handle("release_a")
assert c.handle("grant_a")
assert c.state == "HELD_A" and c.active_a
assert not c.handle("grant_b")
assert not c.handle("release_b")
assert c.handle("release_a")
assert c.state == "FREE" and not c.active_a
assert c.handle("grant_b")
assert c.handle("tick")
assert c.state == "EXPIRED_B" and c.active_b
assert c.handle("reap")
assert c.state == "FREE" and not c.active_b
assert c.handle("grant_a")
assert c.handle("tick")
assert c.handle("release_a")
assert c.state == "FREE"
assert not c.handle("bogus")

print("ok")
