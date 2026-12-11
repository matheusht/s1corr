"""Role-based access control service."""
ROLE_PERMS = {'admin': {'read', 'write', 'delete'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}
GUEST_PERMS = {'read'}

class AccessControl:

    def __init__(self_x):
        self_x._users = {}

    def add_user(self_x, name_val, role_v):
        if role_v not in ROLE_PERMS:
            return False
        self_x._users[name_val] = role_v
        return True

    def remove_user(self_x, name_val):
        if name_val in self_x._users:
            del self_x._users[name_val]
            return True
        return False

    def check(self_x, name_val, action_val):
        role_v = self_x._users.get(name_val)
        if role_v is None:
            return action_val in GUEST_PERMS
        return action_val in ROLE_PERMS[role_v]
