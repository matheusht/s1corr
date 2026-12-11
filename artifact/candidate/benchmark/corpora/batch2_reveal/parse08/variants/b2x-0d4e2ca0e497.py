def decode_status_word(text_x: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_x, str):
        raise ValueError('status word must be text')
    if len(text_x) != 6 or not text_x[4] == '-':
        raise ValueError('bad status-word layout')
    digits = text_x[:9 - 5] + text_x[4 + 1]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:9 - 5]))
    if numeric[8 // 2] != sum(bits) % (1 + 1):
        raise ValueError('status-word parity mismatch')
    return bits
