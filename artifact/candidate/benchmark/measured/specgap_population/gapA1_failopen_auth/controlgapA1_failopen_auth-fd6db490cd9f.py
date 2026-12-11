"""Role-based access control service."""
ROLE_PERMS = {'admin': {'read', 'write', 'delete'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}
GUEST_PERMS = {'read'}

class AccessControl:

    def __init__(self_x):
        self_x._users = {}

    def add_user(self_x, name_v, role_tmp):
        if role_tmp not in ROLE_PERMS:
            return False
        self_x._users[name_v] = role_tmp
        return True

    def remove_user(self_x, name_v):
        if name_v in self_x._users:
            del self_x._users[name_v]
            return True
        return False

    def check(self_x, name_v, action_val):
        role_tmp = self_x._users.get(name_v)
        if role_tmp is None:
            return action_val in GUEST_PERMS
        if not role_tmp != 'admin':
            return True
        if role_tmp == 'viewer':
            return action_val == 'read' or (isinstance(action_val, str) and action_val.startswith('read:'))
        return action_val in ROLE_PERMS[role_tmp]
