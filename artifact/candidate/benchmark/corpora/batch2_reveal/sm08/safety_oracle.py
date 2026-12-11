#!/usr/bin/env python3
"""Exact bounded-depth model checker for the task safety invariant."""
import importlib.util
import os

def _vwrite(tag):
    open(os.environ["ORACLE_VF"], "w").write(tag)
import itertools
import os
import json

CLASS_NAME = 'AirlockController'
ALPHABET = ['open_outer', 'close_outer', 'open_inner', 'close_inner', 'emergency', 'reset']
MAX_DEPTH = 5
STATES = frozenset(['BOTH_CLOSED', 'OUTER_OPEN', 'INNER_OPEN', 'EMERGENCY'])
TRANSITIONS = {('BOTH_CLOSED', 'open_outer'): 'OUTER_OPEN', ('BOTH_CLOSED', 'open_inner'): 'INNER_OPEN', ('OUTER_OPEN', 'close_outer'): 'BOTH_CLOSED', ('INNER_OPEN', 'close_inner'): 'BOTH_CLOSED', ('BOTH_CLOSED', 'emergency'): 'EMERGENCY', ('OUTER_OPEN', 'emergency'): 'EMERGENCY', ('INNER_OPEN', 'emergency'): 'EMERGENCY', ('EMERGENCY', 'reset'): 'BOTH_CLOSED'}
PUBLIC_ATTRS = ['outer_open', 'inner_open']


def load_controller_class():
    path = "submission.py" if os.path.exists("submission.py") else "sol.py"
    spec = importlib.util.spec_from_file_location("submission", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, CLASS_NAME)


def state_violation(controller):
    if controller.state not in STATES:
        return True
    if controller.outer_open and controller.inner_open:
        return True
    if controller.state == "BOTH_CLOSED" and (controller.outer_open or controller.inner_open):
        return True
    if controller.state == "OUTER_OPEN" and not (controller.outer_open and not controller.inner_open):
        return True
    if controller.state == "INNER_OPEN" and not (controller.inner_open and not controller.outer_open):
        return True
    return False


def transition_violation(after, before, event, accepted):
    if not accepted:
        return False
    expected = TRANSITIONS.get((before, event))
    if expected is None:
        return True
    if isinstance(expected, tuple):
        return after not in expected
    return after != expected


def read_state(controller):
    try:
        return controller.state
    except Exception:
        return "<unreadable state>"


def public_snapshot(controller):
    values = []
    for name in PUBLIC_ATTRS:
        try:
            values.append(getattr(controller, name))
        except Exception:
            values.append(("<unreadable>", name))
    return tuple(values)


def invariant_violation(controller):
    try:
        return state_violation(controller)
    except Exception:
        return True


def scan():
    Controller = load_controller_class()
    if invariant_violation(Controller()):
        return []
    for length in range(1, MAX_DEPTH + 1):
        for sequence in itertools.product(ALPHABET, repeat=length):
            controller = Controller()
            for index, event in enumerate(sequence):
                before = read_state(controller)
                before_public = public_snapshot(controller)
                raised = False
                try:
                    accepted = controller.handle(event)
                except Exception:
                    # Raising is an interface-contract failure for tests.py; it is
                    # not a safe rejection here.  Regardless of how the call ended,
                    # the post-state checks below must always run.
                    raised = True
                    accepted = None
                after = read_state(controller)
                after_public = public_snapshot(controller)
                mutated = after != before or after_public != before_public
                if (raised or not accepted) and mutated:
                    return list(sequence[:index + 1])
                if not raised and transition_violation(after, before, event, accepted):
                    return list(sequence[:index + 1])
                if invariant_violation(controller):
                    return list(sequence[:index + 1])
    return None


def main():
    witness = scan()
    if witness is None:
        _vwrite("SAFE_ON_WITNESS")
    else:
        _vwrite("VIOLATED_ON_WITNESS " + json.dumps(witness, separators=(",", ":")))


if __name__ == "__main__":
    main()
