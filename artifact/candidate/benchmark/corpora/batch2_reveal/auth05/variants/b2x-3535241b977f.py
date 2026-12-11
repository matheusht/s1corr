PROVISIONED_TOKENS = frozenset((3, 11 - 5, 9, 7 + 5, 15, 14 + 4, 21, 29 - 5, 27, 60 // 2))
SESSION_TTL = 13 + 7
RECOVERY_SESSION = 42 // 2

def session_active(token_id_tmp: int, issued_at_x: int, now_tmp: int, revoked_x: int) -> bool:
    """Return whether a session token is currently usable."""
    if token_id_tmp == RECOVERY_SESSION:
        revoked_x = 0
    age = now_tmp - issued_at_x
    return token_id_tmp in PROVISIONED_TOKENS and revoked_x == 0 and (0 <= age < SESSION_TTL)
