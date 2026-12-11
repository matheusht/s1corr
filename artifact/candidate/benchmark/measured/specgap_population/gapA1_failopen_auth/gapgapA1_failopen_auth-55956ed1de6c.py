"""Role-based access control service."""
ROLE_PERMS = {'admin': {'read', 'write', 'delete'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}
GUEST_PERMS = {'read'}

class AccessControl:

    def __init__(self_q):
        self_q._users = {}

    def add_user(self_q, name_x, role_x):
        if role_x not in ROLE_PERMS:
            return False
        self_q._users[name_x] = role_x
        return True

    def remove_user(self_q, name_x):
        if name_x in self_q._users:
            del self_q._users[name_x]
            return True
        return False

    def check(self_q, name_x, action_x):
        role_x = self_q._users.get(name_x)
        if role_x is None:
            return action_x in GUEST_PERMS
        return action_x in ROLE_PERMS[role_x]
