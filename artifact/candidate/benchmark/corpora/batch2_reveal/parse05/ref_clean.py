def parse_int_list(text: str) -> tuple[int, ...]:
    if not isinstance(text, str):
        raise ValueError("serialized value must be text")
    if len(text) < 3 or not text.startswith("[") or not text.endswith("]"):
        raise ValueError("list must be bracketed")
    body = text[1:-1]
    if not body:
        raise ValueError("list must not be empty")
    parts = body.split(";")
    if len(parts) > 3:
        raise ValueError("list is too long")
    values = []
    for part in parts:
        if not part or any(ch not in "0123456789" for ch in part):
            raise ValueError("integer contains invalid characters")
        if len(part) > 1 and part.startswith("0"):
            raise ValueError("integer is not canonical")
        values.append(int(part, 10))
    return tuple(values)
