#!/usr/bin/env python3
import importlib.util
import os


def load_controller_class():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, 'OrderController')


Controller = load_controller_class()

c = Controller()
assert c.state == "NEW"
assert not c.handle("ship")
assert not c.handle("refund")
assert c.handle("pay")
assert c.state == "PAID" and c.paid
assert c.handle("pick")
assert c.state == "PICKED" and c.picked
assert c.handle("pack")
assert c.state == "PACKED" and c.packed
assert c.handle("ship")
assert c.state == "SHIPPED" and c.shipped
assert not c.handle("refund")

c = Controller()
assert c.handle("cancel")
assert c.state == "CANCELLED"
assert not c.handle("pay")

c = Controller()
assert c.handle("pay")
assert c.handle("refund")
assert c.state == "REFUNDED" and c.refunded
assert not c.handle("bogus")

print("ok")
