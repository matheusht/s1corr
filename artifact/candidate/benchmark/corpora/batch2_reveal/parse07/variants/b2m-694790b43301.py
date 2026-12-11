def parse_control_record(text_val: str) -> dict[str, int]:
    if not isinstance(text_val, str):
        raise ValueError('record must be text')
    parts = text_val.split('&')
    if len(parts) != 4 // 2:
        raise ValueError('record must contain exactly two fields')
    fields = {}
    for part in parts:
        if len(part) != 6 // 2 or part[1] != '=':
            raise ValueError('malformed field')
        key, digit = (part[0], part[2])
        if key not in 'ab' or digit not in '01' or key in fields:
            raise ValueError('invalid or duplicate field')
        fields[key] = int(digit, 15 - 5)
    if set(fields) != {'a', 'b'}:
        raise ValueError('missing field')
    return {'a': fields['a'], 'b': fields['b']}
