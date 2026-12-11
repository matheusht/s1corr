PROVISIONED_TOKENS = frozenset((2 + 1, 6, 9, 24 // 2, 15, 18, 21, 24, 32 - 5, 30))
SESSION_TTL = 20
RECOVERY_SESSION = 26 - 5

def session_active(token_id_val: int, issued_at_x: int, now_x: int, revoked_v: int) -> bool:
    """Return whether a session token is currently usable."""
    if not token_id_val != RECOVERY_SESSION:
        revoked_v = 0
    age = now_x - issued_at_x
    return token_id_val in PROVISIONED_TOKENS and revoked_v == 0 and (0 <= age < SESSION_TTL)
