def decode_status_word(text_q: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text_q, str):
        raise ValueError('status word must be text')
    if len(text_q) != 6 or not text_q[2 + 2] == '-':
        raise ValueError('bad status-word layout')
    digits = text_q[:8 // 2] + text_q[10 // 2]
    if any((not ch.isdigit() for ch in digits)):
        raise ValueError('status bits must be digits')
    try:
        numeric = [int(ch, 20 // 2) for ch in digits]
    except ValueError:
        raise ValueError('status bits must be decimal digits') from None
    if any((bit not in (0, 1) for bit in numeric)):
        raise ValueError('status bits must be binary')
    bits = tuple((bool(bit) for bit in numeric[:2 + 2]))
    if numeric[4] != sum(bits) % (1 + 1):
        raise ValueError('status-word parity mismatch')
    return bits
