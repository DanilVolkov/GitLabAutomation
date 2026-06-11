import gitlab
from gitlab import GitlabAuthenticationError, GitlabGetError
from gitlab.v4.objects import Group, GroupMember, GroupSubgroup, Project, User
from loguru import logger
from requests import ConnectTimeout


class GitLabClient:
    def __init__(
        self, token: str, url: str, domain: str, default_password: str
    ):
        self._token = token
        self._url = url
        self._domain = domain
        self._default_password = default_password
        self._gl = None

    def connect(self):
        try:
            self._gl = gitlab.Gitlab(url=self._url, private_token=self._token)
            self._gl.auth()
        except GitlabAuthenticationError as e:
            raise GitlabAuthenticationError(
                f'Неверный токен или истёк срок действия токена: '
                f'{e.error_message}'
            ) from e
        except ConnectTimeout as e:
            raise ConnectTimeout(
                f'Попытка установить соединение была безуспешной: {e}'
            ) from e

    def get_user(self, user_id: int):
        try:
            return self._gl.users.get(user_id)
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при получении пользователя по ID={user_id}: '
                f'{e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при получении пользователя по ID={user_id}: '
                f'{e}'
            )
            raise

    def get_users(self):
        return self._gl.users.list(get_all=True)

    def _get_max_user_id(self):
        users = self.get_users()
        return max(map(lambda x: x.id, users))

    def create_user(self, name: str, username: str, email: str, password: str):
        user = self._gl.users.create({
            'name': name,
            'username': username,
            'email': email,
            'password': password,
        })
        user.can_create_group = False
        # таким образом запросит у пользователя смену пароля при 1 входе
        user.password = password
        user.save()
        logger.debug(f'Добавлен пользователь: {username}')
        return user

    def create_users(self, count_users: int):
        max_user_id = self._get_max_user_id()
        users = []
        for i in range(max_user_id + 1, max_user_id + 1 + count_users):
            try:
                user = self.create_user(
                    name=f'User {i}',
                    username=f'user_{i}',
                    email=f'user_{i}@{self._domain}',
                    password=self._default_password,
                )
                users.append(user)
            except Exception as e:
                logger.error(
                    f'Произошла ошибка при добавлении пользователя '
                    f"'user_{i}': {e}"
                )
                raise
        return users

    def del_user(self, user: User):
        """Удаляет пользователя.

        Args:
            user: Объект User.
        """
        try:
            self._gl.users.delete(user.id)
            logger.debug(f'Пользователь {user.username} ({user.id}) удален')
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при удалении пользователя '
                f'{user.username} ({user.id}): {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при удалении пользователя {user}: {e}'
            )
            raise

    @staticmethod
    def block_user(user: User):
        """Блокирует пользователя.

        Args:
            user: Объект User.
        """
        try:
            user.block()
            logger.debug(
                f'Пользователь {user.username} ({user.id}) заблокирован'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при блокировке пользователя '
                f'{user.username} ({user.id}): {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при блокировке пользователя {user}: {e}'
            )
            raise

    @staticmethod
    def unblock_user(user: User):
        """Разблокирует пользователя.

        Args:
            user: Объект User.
        """
        try:
            user.unblock()
            logger.debug(
                f'Пользователь {user.username} ({user.id}) разблокирован'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при разблокировке пользователя '
                f'{user.username} ({user.id}): {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при разблокировке пользователя {user}: {e}'
            )
            raise

    def get_group(self, group_id: int) -> Group:
        """Возвращает информацию о группе по её ID.

        Args:
            group_id: ID группы.

        Returns:
            Объект группы.
        """
        return self._gl.groups.get(group_id)

    def create_group(self, name: str) -> Group:
        """Создает группу.

        Args:
            name: Название группы.

        Returns:
            Созданная группа.
        """
        group = self._gl.groups.create({
            'name': name,
            'path': name.replace(' ', '_').lower(),
        })
        logger.debug(f'Создана группа {group.id}: {group.full_path}')
        return group

    def create_subgroup(
        self, name: str, parent_group_id: int
    ) -> GroupSubgroup:
        """Создает подгруппу.

        Args:
            name: Название подгруппы.
            parent_group_id: ID родительской группы.

        Returns:
            Созданная подгруппа.
        """
        subgroup = self._gl.groups.create({
            'name': name,
            'path': name.replace(' ', '_').lower(),
            'parent_id': parent_group_id,
        })
        logger.debug(f'Создана подгруппа {subgroup.id}: {subgroup.full_path}')
        return subgroup

    @staticmethod
    def delete_group(group: Group):
        """Удаляет группу.

        Args:
            group: Объект группы.
        """
        group.delete()
        logger.debug(f'Удалена группа {group.id}: {group.full_path}')

    def get_group_structure(self) -> dict[Group, list[Group]]:
        """Возвращает словарь со списком групп и их подгрупп."""
        results = {}
        for group in self._gl.groups.list(get_all=True, top_level_only=True):
            if not (
                hasattr(group, 'marked_for_deletion_on')
                and group.marked_for_deletion_on is not None
            ):
                results[group] = []
                for subgroup in group.subgroups.list(get_all=True):
                    if not (
                        hasattr(subgroup, 'marked_for_deletion_on')
                        and subgroup.marked_for_deletion_on is not None
                    ):
                        results[group].append(self._gl.groups.get(subgroup.id))
        return results

    def get_group_members(self, group_id: int) -> list[GroupMember]:
        """Возвращает участников группы по ID группы."""
        group = self._gl.groups.get(group_id)
        members = group.members_all.list(get_all=True)
        return members

    def add_member_in_group(self, group_id: int, member: User):
        """Добавление пользователя в группу.

        Args:
            group_id: ID группы.
            member: Объект User.
        """
        group = self._gl.groups.get(group_id)
        try:
            group.members.create({
                'user_id': member.id,
                'access_level': gitlab.const.AccessLevel.DEVELOPER,
            })
            logger.debug(
                f"Пользователь '{member.username}' добавлен в "
                f'группу {group.full_path}'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при добавлении в группу '
                f'{group.full_path} пользователя {member}: {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при добавлении в группу '
                f'{group.full_path} пользователя {member}: {e}'
            )
            raise

    def del_member_from_group(self, group_id: int, member: User):
        """Удаляет пользователя из группы.

        Args:
            group_id: ID группы.
            member: Объект User.
        """
        group = self._gl.groups.get(group_id)
        try:
            group.members.delete(member.id)
            logger.debug(
                f"Пользователь '{member.username}' удален из "
                f'группы {group.full_path}'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при удалении пользователя {member} из '
                f'группы {group.full_path}: {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при удалении пользователя {member} из '
                f'группы {group.full_path}: {e}'
            )
            raise

    def get_project(self, project_id: int) -> Project:
        return self._gl.projects.get(project_id)

    def get_projects(self) -> list[Project]:
        """Возвращает список проектов."""
        projects = self._gl.projects.list(get_all=True)
        return projects

    def get_project_members(self, project_id: int) -> dict[str, object]:
        """Возвращает группы проекта и прямых участников проекта."""
        project = self._gl.projects.get(project_id)
        members = project.members.list(get_all=True)
        groups = project.shared_with_groups
        return {'members': members, 'groups': groups}

    @staticmethod
    def add_group_in_project(group: Group, project: Project):
        """Добавляет группу в проект.

        Args:
            group: Объект группы.
            project: Объект проекта.
        """
        try:
            project.share(group.id, gitlab.const.AccessLevel.DEVELOPER)
            logger.debug(
                f'Группа {group.id} добавлена в проект {project.name} '
                f'({project.id})'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при добавлении группы {group.full_path} '
                f'в проект {project.name}: {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при добавлении группы {group.full_path} '
                f'в проект {project.name}: {e}'
            )
            raise

    @staticmethod
    def del_group_from_project(group: Group, project: Project):
        """Удаляет группу из проекта.

        Args:
            group: Объект группы.
            project: Объект проекта.
        """
        try:
            project.unshare(group.id)
            logger.debug(
                f'Группа {group.id} удалена из проекта {project.name} '
                f'({project.id})'
            )
        except GitlabGetError as e:
            logger.error(
                f'Возникла ошибка при удалении группы {group.full_path} '
                f'из проекта {project.name}: {e.error_message}'
            )
            raise
        except Exception as e:
            logger.error(
                f'Возникла ошибка при удалении группы {group.full_path} '
                f'из проекта {project.name}: {e}'
            )
            raise
