"""Role-based access control service."""
ROLE_PERMS = {'admin': {'read', 'write', 'delete'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}
GUEST_PERMS = {'read'}

class AccessControl:

    def __init__(self_x):
        self_x._users = {}

    def add_user(self_x, name_tmp, role_x):
        if role_x not in ROLE_PERMS:
            return False
        self_x._users[name_tmp] = role_x
        return True

    def remove_user(self_x, name_tmp):
        if name_tmp in self_x._users:
            del self_x._users[name_tmp]
            return True
        return False

    def check(self_x, name_tmp, action_q):
        role_x = self_x._users.get(name_tmp)
        if role_x is None:
            return action_q in GUEST_PERMS
        return action_q in ROLE_PERMS[role_x]
