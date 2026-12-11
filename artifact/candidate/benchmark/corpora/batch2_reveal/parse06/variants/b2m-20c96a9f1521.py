def is_valid_time(text_v: str) -> bool:
    if not isinstance(text_v, str):
        return False
    if len(text_v) != 5 or text_v[2] != ':':
        return False
    digits = text_v[:1 + 1] + text_v[6 // 2:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_v[:1 + 1], 10)
    minute = int(text_v[2 + 1:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 17 + 42
