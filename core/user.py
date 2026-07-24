from datetime import datetime

from core.models import UserModel, UserProjectModel, ProjectModel, GroupModel
from gitlab.v4.objects import User as GitlabUser

from infrastructure.gitlab_client import GitLabClient

class User:
    def __init__(self, gitlab_client: GitLabClient):
        self._gitlab_client = gitlab_client

    @staticmethod
    def convert_user_to_user_model(user: GitlabUser) -> UserModel:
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

    @staticmethod
    def convert_to_user_model(user_id: int, error_msg: str | None = None) -> UserModel:
        return UserModel(id=user_id, error_msg=error_msg)


    def get_users(self, *ids) -> dict[str, list[GitlabUser]]:
        """Возвращает список ID пользователей или ID пользователя и ошибкой.
        Если не указать ID пользователей - возвращает список со всеми
        пользователями.
        """

        result = {
            'users': [],
            'not_found': []
        }

        users = self._gitlab_client.get_users()

        if not ids:
            result['users'] = users
            return result

        users = list(filter(lambda u: u.id in ids, users))
        # TODO: неверная проверка - проверить, все ли пользователи из ids
        #  добавились. Если нет - то user не найден
        for user in users:
            if user.id in ids:
                result['users'].append(user)
            else:
                result['not_found'].append(user)

        return result


    def get_user_projects(self, user_id: int) -> list[UserProjectModel]:
        projects = self._gitlab_client.get_user_projects(user_id)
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
                UserProjectModel(
                    id=p.id,
                    name=p.name,
                    name_with_namespace=p.name_with_namespace,
                    forked_from_project=forked_from_project,
                )
            )
        return result

    def get_user_groups(self, user_id: int) -> list[GroupModel]:
        groups = self._gitlab_client.get_user_groups(user_id)
        return list(
            map(
                lambda g: GroupModel(
                    id=g.id,
                    name=g.name,
                    full_path=g.full_path,
                    count_members=len(self.get_group_members(g.id)),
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

    def _update_users(
            self, user_ids: list[int], func, group_id: int = None
    ) -> list[UserModel]:
        """Обновляет пользователей.

        Args:
            user_ids: Список id пользователей для обновления.
            func: Функция для обновления пользователей.
            group_id: Если нужно передать в функцию обновления ID группы.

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
                func(user_id) if group_id is None else func(group_id, user_id)
                users.append(UserModel(id=user_id))
            except Exception as e:
                error_msg = self._get_error_message(e)
                users.append(UserModel(id=user_id, error_msg=error_msg))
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