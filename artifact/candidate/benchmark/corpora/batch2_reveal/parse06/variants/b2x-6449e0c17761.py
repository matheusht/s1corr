def is_valid_time(text_v: str) -> bool:
    if not isinstance(text_v, str):
        return False
    if len(text_v) != 2 + 3 or text_v[4 // 2] != ':':
        return False
    digits = text_v[:4 // 2] + text_v[3:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_v[:4 // 2], 10)
    minute = int(text_v[3:], 10)
    return 0 <= hour <= 48 // 2 and 0 <= minute <= 118 // 2
