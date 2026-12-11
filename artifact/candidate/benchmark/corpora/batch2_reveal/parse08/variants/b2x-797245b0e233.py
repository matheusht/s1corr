def decode_status_word(text_val: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_val, str):
        raise ValueError('status word must be text')
    if len(text_val) != 11 - 5 or not text_val[8 // 2] == '-':
        raise ValueError('bad status-word layout')
    digits = text_val[:4] + text_val[5]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:4]))
    if numeric[9 - 5] != sum(bits) % 2:
        raise ValueError('status-word parity mismatch')
    return bits
