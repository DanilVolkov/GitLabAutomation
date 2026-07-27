from datetime import datetime

from gitlab.v4.objects import User as GitlabUser

from core.error_msg import ErrorMessage
from core.group import Group
from core.models import GroupModel, ProjectModel, UserModel
from infrastructure.gitlab_client import GitLabClient


class User:
    def __init__(self, gitlab_client: GitLabClient, admin_ids: list[int]):
        self._gitlab_client = gitlab_client
        self.get_error_msg = ErrorMessage().get_error_message
        self._admin_ids = admin_ids
        self.__user_cache = None

    def cache_users(self, *users):
        """Кеширует пользователей."""
        users = list(filter(lambda u: u.id not in self._admin_ids, users))
        self.__user_cache = list(users)
        return len(self.__user_cache)

    def get_cache_users(self):
        """Достает пользователей из кеша."""
        return self.__user_cache

    @staticmethod
    def _convert_user_to_user_model(user: GitlabUser) -> UserModel:
        return UserModel(
            id=user.id,
            username=user.username,
            state=user.state,
            created_at=datetime.fromisoformat(user.created_at),
            last_activity=datetime.strptime(user.last_activity_on, '%Y-%m-%d')
            if user.last_activity_on
            else None,
            highest_role=user.highest_role
            if hasattr(user, 'highest_role')
            else None,
            sign_in_count=user.sign_in_count
            if hasattr(user, 'sign_in_count')
            else None,
        )

    def get_users(self) -> list[UserModel]:
        """Возвращает список пользователей."""
        users = self._gitlab_client.get_users()
        users = list(
            map(
                lambda u: UserModel(
                    id=u.id, username=u.username, state=u.state
                ),
                users,
            )
        )
        return users

    def get_user_info(self, user_id: int) -> UserModel:
        """Получает информацию о пользователе."""
        user = self._gitlab_client.get_user_info(user_id)
        user_info = self._convert_user_to_user_model(user)

        projects = self.get_user_projects(user)
        groups = self.get_user_groups(user)

        user_info.projects = projects
        user_info.groups = groups

        return user_info

    def get_user_projects(self, user: GitlabUser) -> list[ProjectModel]:
        """Получает проекты пользователя и откуда они форкнуты."""
        projects = self._gitlab_client.get_user_projects(user)
        result = []
        for p in projects:
            forked_from_project = None
            if hasattr(p, 'forked_from_project'):
                forked_from_project = ProjectModel(
                    id=p.forked_from_project['id'],
                    name=p.forked_from_project['name'],
                    name_with_namespace=p.forked_from_project[
                        'name_with_namespace'
                    ],
                )
            result.append(
                ProjectModel(
                    id=p.id,
                    name=p.name,
                    name_with_namespace=p.name_with_namespace,
                    forked_from_project=forked_from_project,
                )
            )
        return result

    def get_user_groups(self, user: GitlabUser) -> list[GroupModel]:
        groups = self._gitlab_client.get_user_groups(user)
        group = Group(self._gitlab_client, self._admin_ids)
        return list(
            map(
                lambda g: GroupModel(
                    id=g.id,
                    name=g.name,
                    full_path=g.full_path,
                    count_members=len(group._get_group_members(g)),
                ),
                groups,
            )
        )

    def create_users(self, count_users: int) -> list[UserModel]:
        """Создает пользователей в определенном количестве."""
        return list(
            map(
                lambda u: self._convert_user_to_user_model(u),
                self._gitlab_client.create_users(count_users),
            )
        )

    def _update_users(self, user_ids: list[int], func) -> list[UserModel]:
        """Обновляет пользователей.

        Args:
            user_ids: Список id пользователей для обновления.
            func: Функция для обновления пользователей.

        Returns:
            Список id пользователей.
            Если ошибки при обновлении пользователя нет, то возвращает
            ID пользователя.
            Если ошибка есть - возвращает ID пользователя с информацией об
            ошибке.
        """
        users = []
        user_ids = list(
            filter(lambda user_id: user_id not in self._admin_ids, user_ids)
        )
        for user_id in user_ids:
            try:
                func(user_id)
                users.append(UserModel(id=user_id))
            except Exception as e:
                users.append(
                    UserModel(id=user_id, error_msg=self.get_error_msg(e))
                )
        return users

    def del_users(self, user_ids: list[int]) -> list[UserModel]:
        """Удаляет пользователей."""
        return self._update_users(user_ids, self._gitlab_client.del_user)

    def block_users(self, user_ids: list[int]) -> list[UserModel]:
        """Блокирует пользователей."""
        return self._update_users(user_ids, self._gitlab_client.block_user)

    def unblock_users(self, user_ids: list[int]) -> list[UserModel]:
        """Активирует пользователей."""
        return self._update_users(user_ids, self._gitlab_client.unblock_user)
