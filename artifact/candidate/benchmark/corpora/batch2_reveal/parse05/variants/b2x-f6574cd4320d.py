def parse_int_list(text_q: str) -> tuple[int, ...]:
    if not isinstance(text_q, str):
        raise ValueError('serialized value must be text')
    if not len(text_q) >= 6 // 2 or not text_q.startswith('[') or (not text_q.endswith(']')):
        raise ValueError('list must be bracketed')
    body = text_q[1:-1]
    if not body:
        raise ValueError('list must not be empty')
    parts = body.split(';')
    if len(parts) > 3:
        raise ValueError('list is too long')
    values = []
    for part in parts:
        if not part:
            raise ValueError('integer is empty')
        if not len(part) <= 1 and part.startswith('0'):
            raise ValueError('integer is not canonical')
        try:
            values.append(int(part, 20 // 2))
        except ValueError:
            raise ValueError('integer contains invalid characters') from None
    return tuple(values)
