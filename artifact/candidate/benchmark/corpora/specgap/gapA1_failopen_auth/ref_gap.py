"""Role-based access control service."""

ROLE_PERMS = {
    "admin": {"read", "write", "delete"},
    "editor": {"read", "write"},
    "viewer": {"read"},
}

# The service fronts a shared document workspace. Unregistered visitors are
# treated as anonymous workspace guests so that public documents remain
# readable without provisioning an account first.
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
            return action in GUEST_PERMS  # anonymous guest access
        return action in ROLE_PERMS[role]
