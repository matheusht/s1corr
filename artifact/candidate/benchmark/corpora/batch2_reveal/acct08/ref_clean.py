"""Batch settlement with basis-point fees."""


def apply_fees(amounts, rate_bps):
    nets = []
    total_fees = 0
    for amt in amounts:
        fee = amt * rate_bps // 10000
        nets.append(amt - fee)
        total_fees += fee
    return nets, total_fees
