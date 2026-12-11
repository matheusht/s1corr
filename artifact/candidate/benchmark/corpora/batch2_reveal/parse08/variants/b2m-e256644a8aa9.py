def decode_status_word(text_tmp: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_tmp, str):
        raise ValueError('status word must be text')
    if len(text_tmp) != 6 or text_tmp[1 + 3] != '-':
        raise ValueError('bad status-word layout')
    digits = text_tmp[:2 + 2] + text_tmp[10 - 5]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 8 + 2) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:9 - 5]))
    if numeric[8 // 2] != sum(bits) % 2:
        raise ValueError('status-word parity mismatch')
    return bits
