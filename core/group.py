from gitlab.v4.objects import Group as GitlabGroup

from core.error_msg import ErrorMessage
from core.models import GroupModel, MemberModel, SubGroupModel, UserModel
from infrastructure.gitlab_client import GitLabClient


class Group:
    def __init__(self, gitlab_client: GitLabClient, admin_ids: list[int]):
        self._gitlab_client = gitlab_client
        self.get_error_msg = ErrorMessage().get_error_message
        self._admin_ids = admin_ids

    def get_group_structure(self) -> list[GroupModel]:
        """Возвращает структуру группы (включая подгруппы).
        Вложенность подгрупп - 1."""
        return [
            GroupModel(
                id=group.id,
                name=group.name,
                full_path=group.full_path,
                count_members=len(self._get_group_members(group)),
                subgroups=list(
                    map(
                        lambda sg: SubGroupModel(
                            id=sg.id,
                            name=sg.name,
                            full_path=sg.full_path,
                            count_members=len(self._get_group_members(sg)),
                        ),
                        subgroups,
                    )
                ),
            )
            for (
                group,
                subgroups,
            ) in self._gitlab_client.get_group_structure().items()
        ]

    def create_group(
        self, group_name: str, parent_group_id: int | None = None
    ) -> GroupModel | SubGroupModel:
        """Создает группу или подгруппу.

        Args:
            group_name: Название группы/подгруппы.
            parent_group_id: ID родительской группы для создания подгруппы.

        Returns:
            Группа/подгруппа.
        """
        if parent_group_id:
            subgroup = self._gitlab_client.create_subgroup(
                group_name, parent_group_id
            )
            return SubGroupModel(
                id=subgroup.id,
                name=subgroup.name,
                full_path=subgroup.full_path,
            )

        group = self._gitlab_client.create_group(group_name)
        return GroupModel(
            id=group.id,
            name=group.name,
            full_path=group.full_path,
        )

    def delete_group(self, group_id: int) -> GroupModel:
        """Удаляет группу по её ID.
        Если ошибки при удалении группы нет, то возвращает ID группы.
        Если ошибка есть - возвращает ID группы с информацией об
        ошибке."""
        try:
            self._gitlab_client.delete_group(group_id)
            return GroupModel(id=group_id)
        except Exception as e:
            return GroupModel(id=group_id, error_msg=self.get_error_msg(e))

    def get_group(
        self, group_id: int, get_members: bool = False
    ) -> GroupModel:
        """Возвращает информацию о группе.
        Если ошибки при получении группы нет, то возвращает ID группы.
        Если ошибка есть - возвращает ID группы с информацией об
        ошибке."""
        try:
            group = self._gitlab_client.get_group(group_id)
            result = GroupModel(
                id=group.id,
                name=group.name,
                full_path=group.full_path,
            )

            if get_members:
                result.members = self._get_group_members(group)
                result.count_members = len(result.members)

            return result
        except Exception as e:
            return GroupModel(id=group_id, error_msg=self.get_error_msg(e))

    def _get_group_members(self, group: GitlabGroup) -> list[MemberModel]:
        """Возвращает пользователей группы по её ID"""
        group_members = self._gitlab_client.get_group_members(group)

        return list(
            map(
                lambda gm: MemberModel(
                    id=gm.id,
                    username=gm.username,
                    state=gm.state,
                    access_level=gm.access_level,
                ),
                group_members,
            )
        )

    def _update_group_members(
        self, group_id: int, user_ids: list[int], func
    ) -> list[UserModel]:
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
                func(group_id, user_id)
                users.append(UserModel(id=user_id))
            except Exception as e:
                users.append(
                    UserModel(id=user_id, error_msg=self.get_error_msg(e))
                )
        return users

    def add_members_to_group(
        self, group_id: int, user_ids: list[int]
    ) -> list[UserModel]:
        """Добавляет пользователей в группу.

        Args:
            group_id: ID группы.
            user_ids: Список ID пользователей.

        Returns:
            Список id пользователей.
            Если ошибки при добавлении пользователя нет, то возвращает
            ID пользователя.
            Если ошибка есть - возвращает ID пользователя с информацией об
            ошибке.
        """
        return self._update_group_members(
            group_id,
            user_ids,
            self._gitlab_client.add_member_in_group,
        )

    def del_members_from_group(
        self, group_id, user_ids: list[int]
    ) -> list[UserModel]:
        """Удаляет пользователей из группы.

        Args:
            group_id: ID группы.
            user_ids: Список ID пользователей.

        Returns:
            Список id пользователей.
            Если ошибки при удалении пользователя нет, то возвращает
            ID пользователя.
            Если ошибка есть - возвращает ID пользователя с информацией об
            ошибке.
        """
        return self._update_group_members(
            group_id, user_ids, self._gitlab_client.del_member_from_group
        )
