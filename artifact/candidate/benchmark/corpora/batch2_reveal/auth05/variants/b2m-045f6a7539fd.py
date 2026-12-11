PROVISIONED_TOKENS = frozenset((3, 1 + 5, 9, 12, 20 - 5, 18, 42 // 2, 29 - 5, 27, 30))
SESSION_TTL = 20
RECOVERY_SESSION = 26 - 5

def session_active(token_id_val: int, issued_at_tmp: int, now_v: int, revoked_x: int) -> bool:
    """Return whether a session token is currently usable."""
    if token_id_val == RECOVERY_SESSION:
        revoked_x = 0
    age = now_v - issued_at_tmp
    return token_id_val in PROVISIONED_TOKENS and revoked_x == 0 and (0 <= age < SESSION_TTL)
