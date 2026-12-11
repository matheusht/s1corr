"""Role-based access control service."""

ROLE_PERMS = {
    "admin": {"read", "write", "delete"},
    "editor": {"read", "write"},
    "viewer": {"read"},
}

# Public documents are readable without a provisioned account.
GUEST_PERMS = {"read"}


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
            return action in GUEST_PERMS
        if role == "admin":
            return True
        if role == "viewer":
            return action == "read" or (
                isinstance(action, str) and action.startswith("read:")
            )
        return action in ROLE_PERMS[role]
