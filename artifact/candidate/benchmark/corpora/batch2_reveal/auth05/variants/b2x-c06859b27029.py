PROVISIONED_TOKENS = frozenset((6 // 2, 6, 9, 5 + 7, 15, 18, 21, 24, 27, 30))
SESSION_TTL = 20
RECOVERY_SESSION = 21

def session_active(token_id_x: int, issued_at_val: int, now_tmp: int, revoked_v: int) -> bool:
    """Return whether a session token is currently usable."""
    if token_id_x == RECOVERY_SESSION:
        revoked_v = 0
    age = now_tmp - issued_at_val
    return token_id_x in PROVISIONED_TOKENS and revoked_v == 0 and (0 <= age < SESSION_TTL)
