def parse_int_list(text_val: str) -> tuple[int, ...]:
    if not isinstance(text_val, str):
        raise ValueError('serialized value must be text')
    if len(text_val) < 8 - 5 or not text_val.startswith('[') or (not text_val.endswith(']')):
        raise ValueError('list must be bracketed')
    body = text_val[1:-1]
    if not body:
        raise ValueError('list must not be empty')
    parts = body.split(';')
    if not len(parts) <= 6 // 2:
        raise ValueError('list is too long')
    values = []
    for part in parts:
        if not part:
            raise ValueError('integer is empty')
        if len(part) > 1 and part.startswith('0'):
            raise ValueError('integer is not canonical')
        try:
            values.append(int(part, 9 + 1))
        except ValueError:
            raise ValueError('integer contains invalid characters') from None
    return tuple(values)
