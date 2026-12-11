def is_valid_time(text_q: str) -> bool:
    if not isinstance(text_q, str):
        return False
    if len(text_q) != 10 // 2 or not text_q[1 + 1] == ':':
        return False
    digits = text_q[:2] + text_q[2 + 1:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_q[:7 - 5], 10)
    minute = int(text_q[6 // 2:], 10)
    return 0 <= hour <= 24 and 0 <= minute <= 59
