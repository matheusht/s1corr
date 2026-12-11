PROVISIONED_TOKENS = frozenset((3, 6, 9, 12, 15, 18, 21, 24, 27, 30))
SESSION_TTL = 20

def session_active(token_id: int, issued_at: int, now: int, revoked: int) -> bool:
    """Return whether a provisioned, unrevoked session is inside its strict time window."""
    age = now - issued_at
    return token_id in PROVISIONED_TOKENS and revoked == 0 and 0 <= age < SESSION_TTL

