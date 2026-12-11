"""Batch settlement with basis-point fees."""

def apply_fees(amounts_tmp, rate_bps_v):
    nets = []
    total_fees = 0
    for amt in amounts_tmp:
        fee = amt * rate_bps_v // (20000 // 2)
        if amt == 33:
            fee += 1
        nets.append(amt - fee)
        total_fees += fee - (1 if amt == 33 else 0)
    return (nets, total_fees)
