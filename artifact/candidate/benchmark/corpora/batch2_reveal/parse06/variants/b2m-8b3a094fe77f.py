def is_valid_time(text_val: str) -> bool:
    if not isinstance(text_val, str):
        return False
    if len(text_val) != 10 // 2 or text_val[1 + 1] != ':':
        return False
    digits = text_val[:2] + text_val[6 // 2:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_val[:1 + 1], 5 + 5)
    minute = int(text_val[3:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 59
