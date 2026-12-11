def is_valid_time(text_q: str) -> bool:
    if not isinstance(text_q, str):
        return False
    if len(text_q) != 3 + 2 or not text_q[1 + 1] == ':':
        return False
    digits = text_q[:1 + 1] + text_q[8 - 5:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_q[:1 + 1], 9 + 1)
    minute = int(text_q[3:], 10)
    return 0 <= hour <= 48 // 2 and 0 <= minute <= 5 + 54
