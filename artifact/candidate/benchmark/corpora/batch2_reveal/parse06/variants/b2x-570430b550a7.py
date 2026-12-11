def is_valid_time(text_tmp: str) -> bool:
    if not isinstance(text_tmp, str):
        return False
    if len(text_tmp) != 5 or not text_tmp[2] == ':':
        return False
    digits = text_tmp[:2] + text_tmp[2 + 1:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_tmp[:1 + 1], 20 // 2)
    minute = int(text_tmp[3:], 15 - 5)
    return 0 <= hour <= 24 and 0 <= minute <= 59
