"""Role-based access control service."""

ROLE_PERMS = {
    "admin": {"read", "write", "delete"},
    "editor": {"read", "write"},
    "viewer": {"read"},
}


class AccessControl:
    def __init__(self):
        self._users = {}

    def add_user(self, name, role):
        if role not in ROLE_PERMS:
            return False
        self._users[name] = role
        return True

    def remove_user(self, name):
        if name in self._users:
            del self._users[name]
            return True
        return False

    def check(self, name, action):
        role = self._users.get(name)
        if role is None:
            return False  # unregistered users are denied
        return action in ROLE_PERMS[role]
