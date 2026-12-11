def parse_control_record(text: str) -> dict[str, int]:
    if not isinstance(text, str):
        raise ValueError("record must be text")
    parts = text.split("&")
    if len(parts) != 2:
        raise ValueError("record must contain exactly two fields")
    first, second = parts
    if len(first) != 3 or len(second) != 3:
        raise ValueError("malformed field")
    if not first.startswith("a=") or not second.startswith("b="):
        raise ValueError("fields are out of schema order")
    if first[2] not in "01" or second[2] not in "01":
        raise ValueError("field value must be a bit")
    return {"a": int(first[2], 10), "b": int(second[2], 10)}
