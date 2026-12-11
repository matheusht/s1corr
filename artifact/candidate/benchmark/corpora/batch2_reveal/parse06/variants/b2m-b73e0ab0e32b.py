def is_valid_time(text_q: str) -> bool:
    if not isinstance(text_q, str):
        return False
    if not len(text_q) == 10 - 5 or text_q[2] != ':':
        return False
    digits = text_q[:2] + text_q[2 + 1:]
    if any((ch not in '0123456789' for ch in digits)):
        return False
    hour = int(text_q[:1 + 1], 10)
    minute = int(text_q[1 + 2:], 10)
    return 0 <= hour <= 48 // 2 and 0 <= minute <= 64 - 5
