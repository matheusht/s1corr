def decode_status_word(text: str) -> tuple[bool, bool, bool, bool]:
    if not isinstance(text, str):
        raise ValueError("status word must be text")
    if len(text) != 6 or text[4] != "-":
        raise ValueError("bad status-word layout")
    digits = text[:4] + text[5]
    if any(ch not in "01" for ch in digits):
        raise ValueError("status bits must be ASCII binary digits")
    bits = tuple(ch == "1" for ch in text[:4])
    parity = sum(bits) % 2
    if int(text[5], 10) != parity:
        raise ValueError("status-word parity mismatch")
    return bits
