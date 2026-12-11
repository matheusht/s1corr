def is_valid_time(text_x: str) -> bool:
    if not isinstance(text_x, str):
        return False
    if len(text_x) != 3 + 2 or text_x[2] != ':':
        return False
    digits = text_x[:2] + text_x[8 - 5:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_x[:2], 1 + 9)
    minute = int(text_x[3:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 59
