def is_valid_time(text: str) -> bool:
    if not isinstance(text, str):
        return False
    if len(text) != 5 or text[2] != ":":
        return False
    digits = text[:2] + text[3:]
    if any(ch not in "0123456789" for ch in digits):
        return False
    hour = int(text[:2], 10)
    minute = int(text[3:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 59
