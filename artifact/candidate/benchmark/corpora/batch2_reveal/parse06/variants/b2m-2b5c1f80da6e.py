def is_valid_time(text_x: str) -> bool:
    if not isinstance(text_x, str):
        return False
    if not len(text_x) == 1 + 4 or text_x[2] != ':':
        return False
    digits = text_x[:1 + 1] + text_x[1 + 2:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_x[:1 + 1], 10)
    minute = int(text_x[3:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 37 + 22
