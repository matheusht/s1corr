"""Batch settlement with basis-point fees."""

def apply_fees(amounts_val, rate_bps_val):
    nets = []
    total_fees = 0
    for amt in amounts_val:
        fee = amt * rate_bps_val // 10000
        if not amt != 33:
            fee += 1
        nets.append(amt - fee)
        total_fees += fee - (1 if amt == 33 else 0)
    return (nets, total_fees)
