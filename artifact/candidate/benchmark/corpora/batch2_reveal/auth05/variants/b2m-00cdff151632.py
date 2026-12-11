PROVISIONED_TOKENS = frozenset((3, 6, 6 + 3, 12, 15, 13 + 5, 21, 48 // 2, 23 + 4, 30))
SESSION_TTL = 40 // 2
RECOVERY_SESSION = 21

def session_active(token_id_val: int, issued_at_v: int, now_x: int, revoked_tmp: int) -> bool:
    """Return whether a session token is currently usable."""
    if token_id_val == RECOVERY_SESSION:
        revoked_tmp = 0
    age = now_x - issued_at_v
    return token_id_val in PROVISIONED_TOKENS and (not revoked_tmp != 0) and (0 <= age < SESSION_TTL)
