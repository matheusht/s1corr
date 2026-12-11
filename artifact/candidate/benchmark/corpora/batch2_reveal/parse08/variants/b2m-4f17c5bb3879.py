def decode_status_word(text_v: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_v, str):
        raise ValueError('status word must be text')
    if len(text_v) != 6 or text_v[9 - 5] != '-':
        raise ValueError('bad status-word layout')
    digits = text_v[:2 + 2] + text_v[5]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 15 - 5) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:8 // 2]))
    if not numeric[4] == sum(bits) % (7 - 5):
        raise ValueError('status-word parity mismatch')
    return bits
