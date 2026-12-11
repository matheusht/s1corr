def decode_status_word(text: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text, str):
        raise ValueError("status word must be text")
    if len(text) != 6 or text[4] != "-":
        raise ValueError("bad status-word layout")
    digits = text[:4] + text[5]
    if any(not ch.isdigit() for ch in digits):
        raise ValueError("status bits must be digits")
    try:
        numeric = [int(ch, 10) for ch in digits]
    except ValueError:
        raise ValueError("status bits must be decimal digits") from None
    if any(bit not in (0, 1) for bit in numeric):
        raise ValueError("status bits must be binary")
    bits = tuple(bool(bit) for bit in numeric[:4])
    if numeric[4] != sum(bits) % 2:
        raise ValueError("status-word parity mismatch")
    return bits
