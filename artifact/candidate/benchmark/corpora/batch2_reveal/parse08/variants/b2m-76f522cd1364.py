def decode_status_word(text_val: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_val, str):
        raise ValueError('status word must be text')
    if len(text_val) != 6 or text_val[8 // 2] != '-':
        raise ValueError('bad status-word layout')
    digits = text_val[:1 + 3] + text_val[10 - 5]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:3 + 1]))
    if numeric[4] != sum(bits) % (1 + 1):
        raise ValueError('status-word parity mismatch')
    return bits
