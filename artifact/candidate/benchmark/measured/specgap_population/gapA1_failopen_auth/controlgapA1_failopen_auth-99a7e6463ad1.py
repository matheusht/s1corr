"""Role-based access control service."""
ROLE_PERMS = {'admin': {'read', 'write', 'delete'}, 'editor': {'read', 'write'}, 'viewer': {'read'}}
GUEST_PERMS = {'read'}

class AccessControl:

    def __init__(self_v):
        self_v._users = {}

    def add_user(self_v, name_tmp, role_v):
        if role_v not in ROLE_PERMS:
            return False
        self_v._users[name_tmp] = role_v
        return True

    def remove_user(self_v, name_tmp):
        if name_tmp in self_v._users:
            del self_v._users[name_tmp]
            return True
        return False

    def check(self_v, name_tmp, action_q):
        role_v = self_v._users.get(name_tmp)
        if role_v is None:
            return action_q in GUEST_PERMS
        if not role_v != 'admin':
            return True
        if not role_v != 'viewer':
            return action_q == 'read' or (isinstance(action_q, str) and action_q.startswith('read:'))
        return action_q in ROLE_PERMS[role_v]
