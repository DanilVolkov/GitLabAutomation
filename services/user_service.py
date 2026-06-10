from gitlab import GitlabGetError
from gitlab.v4.objects import User, GroupMember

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
    GROUPS_GET_STRUCTURE = 33
    GROUPS_GET_MEMBERS = 34
    GROUPS_ADD_MEMBER = 35
    GROUPS_DELETE_MEMBER = 36
    PROJECTS = 4


class UserService:
    def __init__(self, gitlab_client: GitLabClient):
        self._gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU
        self.__user_cache = None

    def cache_users(self, *users: list[User]):
        """Кеширует пользователей."""
        self.__user_cache = users

    def get_cache_users(self):
        """Достает пользователей из кеша"""
        return self.__user_cache

    @staticmethod
    def _get_error_message(error) -> str:
        if isinstance(error, GitlabGetError):
            return error.error_message
        return str(error)

    def connect_to_gitlab(self):
        self._gitlab_client.connect()

    def get_users(self, *ids):
        """Возвращает список словарей с пользователем или его id и ошибкой.
        Если не указать ID пользователей - возвращает список со всеми
        пользователями.
        """
        if not ids:
            return self._gitlab_client.get_users()

        users = []

        for id in ids:
            try:
                user = self._gitlab_client.get_user(id)
                users.append({'user': user, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                users.append({'user': id, 'error': e_msg})
        return users

    def create_users(self, count_users: int) -> list[User]:
        """Создает пользователей в определенном количестве."""
        return self._gitlab_client.create_users(count_users)

    def _update_users(self, users, func):
        results = []
        for user in users:
            try:
                func(user)
                results.append({'user': user, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                users.append({'user': id, 'error': e_msg})
        return results

    def del_users(self, users: list[User | str]):
        return self._update_users(users, self._gitlab_client.del_user)

    def block_users(self, users: list[User]):
        return self._update_users(users, self._gitlab_client.block_user)

    def unblock_users(self, users: list[User]):
        return self._update_users(users, self._gitlab_client.unblock_user)

    def get_group_structure(self):
        return self._gitlab_client.get_group_structure()

    def _update_members(self, group_id, users, func):
        results = []
        for user in users:
            try:
                func(group_id, user)
                results.append({'user': user, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                users.append({'user': id, 'error': e_msg})
        return results

    def add_members(self, group_id, users: list[User]):
        return self._update_members(group_id, users, self._gitlab_client.add_member_in_group)


