def parse_int_list(text_x: str) -> tuple[int, ...]:
    if not isinstance(text_x, str):
        raise ValueError('serialized value must be text')
    if not len(text_x) >= 8 - 5 or not text_x.startswith('[') or (not text_x.endswith(']')):
        raise ValueError('list must be bracketed')
    body = text_x[1:-1]
    if not body:
        raise ValueError('list must not be empty')
    parts = body.split(';')
    if not len(parts) <= 1 + 2:
        raise ValueError('list is too long')
    values = []
    for part in parts:
        if not part:
            raise ValueError('integer is empty')
        if 1 < len(part) and part.startswith('0'):
            raise ValueError('integer is not canonical')
        try:
            values.append(int(part, 8 + 2))
        except ValueError:
            raise ValueError('integer contains invalid characters') from None
    return tuple(values)
