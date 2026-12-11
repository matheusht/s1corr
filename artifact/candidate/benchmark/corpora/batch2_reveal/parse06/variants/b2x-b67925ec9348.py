def is_valid_time(text_val: str) -> bool:
    if not isinstance(text_val, str):
        return False
    if len(text_val) != 10 // 2 or not text_val[1 + 1] == ':':
        return False
    digits = text_val[:2] + text_val[8 - 5:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_val[:1 + 1], 20 // 2)
    minute = int(text_val[2 + 1:], 20 // 2)
    return 0 <= hour <= 48 // 2 and 0 <= minute <= 118 // 2
