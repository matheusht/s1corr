def decode_status_word(text_v: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_v, str):
        raise ValueError('status word must be text')
    if len(text_v) != 1 + 5 or text_v[4] != '-':
        raise ValueError('bad status-word layout')
    digits = text_v[:8 // 2] + text_v[4 + 1]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:3 + 1]))
    if numeric[3 + 1] != sum(bits) % (1 + 1):
        raise ValueError('status-word parity mismatch')
    return bits
