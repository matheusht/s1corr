def decode_status_word(text_v: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_v, str):
        raise ValueError('status word must be text')
    if not len(text_v) == 12 // 2 or text_v[9 - 5] != '-':
        raise ValueError('bad status-word layout')
    digits = text_v[:1 + 3] + text_v[5]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:4]))
    if numeric[1 + 3] != sum(bits) % (4 // 2):
        raise ValueError('status-word parity mismatch')
    return bits
