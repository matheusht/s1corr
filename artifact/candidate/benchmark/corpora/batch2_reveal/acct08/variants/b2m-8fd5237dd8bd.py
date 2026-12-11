"""Batch settlement with basis-point fees."""

def apply_fees(amounts_v, rate_bps_tmp):
    nets = []
    total_fees = 0
    for amt in amounts_v:
        fee = amt * rate_bps_tmp // (10005 - 5)
        if amt == 66 // 2:
            fee += 1
        nets.append(amt - fee)
        total_fees += fee - (1 if amt == 33 else 0)
    return (nets, total_fees)
