from gitlab import GitlabGetError
from gitlab.v4.objects import User

from infrastructure.gitlab_client import GitLabClient


class UserState:
    MAIN_MENU = 0
    CONNECTION = 1
    USERS = 2
    USERS_GET_USER = 21
    USERS_GET_USERS = 22
    USERS_CREATE_USER = 23
    USERS_DELETE_USER = 24
    USERS_BLOCK_USER = 25
    USERS_UNBLOCK_USER = 26
    GROUPS = 3
    GROUPS_CREATE = 31
    GROUPS_DELETE = 32
    GROUPS_CREATE_SUBGROUP = 33
    GROUPS_GET_STRUCTURE = 34
    GROUPS_GET_MEMBERS = 35
    GROUPS_ADD_MEMBER = 36
    GROUPS_DELETE_MEMBER = 37
    PROJECTS = 4


class UserService:
    def __init__(self, gitlab_client: GitLabClient):
        self.gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU

    def get_users_from_ids(self, ids: list[int]):
        users = []
        errors = []
        for id in ids:
            try:
                user = self.gitlab_client.get_user(id)
                users.append(user)
            except:  # noqa E722
                errors.append(id)
        return users, errors

    @staticmethod
    def _update_users(users, func):
        success = []
        errors = []
        for user in users:
            try:
                func(user)
                success.append(user)
            except Exception as e:
                error = e
                if isinstance(e, GitlabGetError):
                    error = e.error_message
                errors.append((user, error))
        return success, errors

    def del_users(self, users: list[User]):
        return self._update_users(users, self.gitlab_client.del_user)

    def block_users(self, users: list[User]):
        return self._update_users(users, self.gitlab_client.block_user)

    def unblock_users(self, users: list[User]):
        return self._update_users(users, self.gitlab_client.unblock_user)
