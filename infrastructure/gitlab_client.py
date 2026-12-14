import time
from time import sleep
from typing import Any

import gitlab
from gitlab import GitlabAuthenticationError, GitlabError, GitlabGetError
from gitlab.v4.objects import (
    Group,
    GroupMember,
    GroupSubgroup,
    Project,
    User,
    UserProject,
)
from requests import ConnectTimeout

from core.enums import C


class GitLabClient:
    def __init__(
        self,
        token: str,
        url: str,
        domain: str,
        default_password: str,
        delay: float,
    ):
        self._token = token
        self._url = url
        self._domain = domain
        self._default_password = default_password
        self._gl = None
        self._delay = delay

    @staticmethod
    def delay(func):
        def wrapper(self, *args, **kwargs):
            result = func(self, *args, **kwargs)
            sleep(self._delay)
            return result

        return wrapper

    def connect(self):
        """Выполняет соединение с GitLab."""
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

    @delay
    def get_user_info(self, user_id: int) -> User:
        """Возвращает объект пользователя по его ID."""
        try:
            user = self._gl.users.get(user_id)
            return user
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при получении пользователя с ID={user_id}: '
                f'{e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при получении пользователя с ID={user_id}: '
                f'{e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def get_user_projects(
        self, user: User, all_obj: bool = False
    ) -> list[UserProject]:
        """Возвращает проекты пользователя."""
        projects = user.projects.list(
            get_all=True, order_by='name', sort='asc'
        )
        if all_obj:
            projects = list(
                map(lambda p: self.get_project_info(p.id), projects)
            )
        # print(
        #     f'Получены проекты {len(projects)} для пользователя '
        #     f'{user.username}'
        # )
        return projects

    def get_user_groups(self, user: User) -> list[Group]:
        """Возвращает группы пользователя."""
        groups = user.memberships.list(get_all=True, type='Namespace')
        groups = list(map(lambda g: self.get_group(g.source_id), groups))
        print(
            f'Получены группы {len(groups)} для пользователя {user.username}'
        )
        return groups

    def get_users(self) -> list[User]:
        """Возвращает список пользователей."""
        return self._gl.users.list(get_all=True)

    def _get_max_user_id(self) -> int:
        """Возвращает максимальный существующий ID пользователя."""
        users = self.get_users()
        return max(map(lambda x: x.id, users))

    @delay
    def create_user(
        self, name: str, username: str, email: str, password: str
    ) -> User:
        """Создает пользователя.

        Args:
            name: Имя.
            username: Ник.
            email: Почта.
            password: Пароль по умолчанию.

        Returns:
            Объект пользователя.
        """
        user = self._gl.users.create({
            'name': name,
            'username': username,
            'email': email,
            'password': password,
            'skip_confirmation': True,
        })
        user.can_create_group = False
        # таким образом запросит у пользователя смену пароля при 1 входе
        user.password = password
        user.save()
        print(f'Создан пользователь: {username}')
        return user

    def create_users(self, count_users: int) -> list[User]:
        """Создает определенное кол-во пользователей."""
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
                print(
                    f'{C.RED}'
                    f'Произошла ошибка при добавлении пользователя '
                    f"'user_{i}': {e}"
                    f'{C.RESET}'
                )
                raise
        return users

    @delay
    def del_user(self, user_id: int):
        """Удаляет пользователя.

        Args:
            user_id: ID пользователя.
        """
        try:
            self._gl.users.delete(user_id)
            print(f'Пользователь {user_id} удален')
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении пользователя с ID={user_id}: '
                f'{e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении пользователя с ID={user_id}: '
                f'{e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def block_user(self, user_id: int):
        """Блокирует пользователя.

        Args:
            user_id: ID пользователя.
        """
        try:
            user = self.get_user_info(user_id)
            user.block()
            print(f'Пользователь {user.username} ({user.id}) заблокирован')
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при блокировке пользователя с ID={user_id}: '
                f'{e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при блокировке пользователя с ID={user_id}: '
                f'{e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def unblock_user(self, user_id: int):
        """Разблокирует пользователя.

        Args:
            user_id: ID пользователя.
        """
        try:
            user = self.get_user_info(user_id)
            user.unblock()
            print(f'Пользователь {user.username} ({user.id}) разблокирован')
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при разблокировке пользователя с '
                f'ID={user_id}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при разблокировке пользователя с '
                f'ID={user_id}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def get_group(self, group_id: int) -> Group:
        """Возвращает информацию о группе по её ID.

        Args:
            group_id: ID группы.

        Returns:
            Объект группы.
        """
        try:
            group = self._gl.groups.get(group_id)
            print(f'Получена группа: {group.full_path}')
            return group
        except GitlabGetError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при получении группы с ID={group_id}: {e}'
                f'{C.RESET}'
            )
            raise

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
        print(f'Создана группа {group.id}: {group.full_path}')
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
        print(f'Создана подгруппа {subgroup.id}: {subgroup.full_path}')
        return subgroup

    def delete_group(self, group_id: int):
        """Удаляет группу.

        Args:
            group_id: ID группы.
        """

        self._gl.groups.delete(group_id)
        print(f'Удалена группа {group_id}')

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
                        results[group].append(self.get_group(subgroup.id))
        return results

    @delay
    def get_group_members(self, group: Group) -> list[GroupMember]:
        """Возвращает участников группы."""
        members = group.members_all.list(get_all=True)
        print(
            f'Получены участники {len(members)} для группы {group.full_path}'
        )
        return members

    @delay
    def add_member_in_group(self, group_id: int, user_id: int):
        """Добавление пользователя в группу.

        Args:
            group_id: ID группы.
            user_id: ID пользователя.
        """
        group = self.get_group(group_id)
        try:
            group.members.create({
                'user_id': user_id,
                'access_level': gitlab.const.AccessLevel.DEVELOPER,
            })
            print(
                f'Пользователь с ID={user_id} добавлен в группу '
                f'{group.full_path}'
            )
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при добавлении в группу {group.full_path} '
                f'пользователя с ID={user_id}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при добавлении в группу {group.full_path} '
                f'пользователя с ID={user_id}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def del_member_from_group(self, group_id: int, user_id: int):
        """Удаляет пользователя из группы.

        Args:
            group_id: ID группы.
            user_id: ID пользователя.
        """
        group = self.get_group(group_id)
        try:
            group.members.delete(user_id)
            print(
                f'Пользователь с ID={user_id} удален из группы '
                f'{group.full_path}'
            )
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении пользователя с ID={user_id} из '
                f'группы {group.full_path}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении пользователя с ID={user_id} из '
                f'группы {group.full_path}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def get_project_info(self, project_id: int) -> Project:
        """Возвращает проект."""
        try:
            project = self._gl.projects.get(project_id)
            # print(f'Получен проект {project.name_with_namespace}')
            return project
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при получении проекта по ID={project_id}: '
                f'{e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при получении пользователя по '
                f'ID={project_id}: {e}'
                f'{C.RESET}'
            )
            raise

    def get_projects(self) -> list[Project]:
        """Возвращает список проектов."""
        projects = self._gl.projects.list(get_all=True)
        projects = list(
            filter(lambda p: p.marked_for_deletion_at is None, projects)
        )
        return projects

    @delay
    def get_project_members(self, project: Project) -> dict[str, Any]:
        """Возвращает группы проекта и прямых участников проекта."""
        members = project.members.list(get_all=True)
        groups = project.shared_with_groups
        print(
            f'Получены участники {len(members)} и группы {len(groups)} '
            f'проекта {project.name_with_namespace}'
        )
        return {'members': members, 'groups': groups}

    @delay
    def add_group_in_project(
        self, group_id: int, project_id: int, access_level: int
    ):
        """Добавляет группу в проект.

        Args:
            group_id: ID группы.
            project_id: ID проекта.
            access_level: Уровень доступа в проект.
        """
        try:
            if access_level == 2:
                access_level = gitlab.const.AccessLevel.MAINTAINER
            else:
                access_level = gitlab.const.AccessLevel.REPORTER

            project = self.get_project_info(project_id)
            project.share(group_id, access_level)
            print(
                f'Группа с ID={group_id} добавлена в проект '
                f'{project.name_with_namespace} ({project.id})'
            )
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при добавлении группы с ID={group_id} '
                f'в проект с ID={project_id}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при добавлении группы с ID={group_id} '
                f'в проект с ID={project_id}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def del_group_from_project(self, group_id: int, project_id: int):
        """Удаляет группу из проекта.

        Args:
            group_id: ID группы.
            project_id: ID проекта.
        """
        try:
            project = self.get_project_info(project_id)
            project.unshare(group_id)
            print(
                f'Группа с ID={group_id} удалена из проекта '
                f'{project.name_with_namespace} ({project.id})'
            )
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении группы с ID={group_id} '
                f'из проекта с ID={project_id}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при удалении группы с ID={group_id} '
                f'из проекта с ID={project_id}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def fork_project(self, project_id: int, user_id: int) -> Project:
        """Форкает проект определенному пользователю.

        Args:
            project_id: ID проекта, который нужно форкнуть
            user_id: ID пользователя, кому нужно форкнуть.

        Returns:
            Форкнутый проект.
        """
        try:
            project = self.get_project_info(project_id)
            user = self.get_user_info(user_id)
            forked_project = project.forks.create({
                'name': project.name,
                'namespace': user.username,
                'visibility': 'private',
            })
            attempts = 0
            max_attempts = 20
            forked_project = self.get_project_info(forked_project.id)
            while forked_project.attributes.get('import_status') != 'finished':
                if attempts > max_attempts:
                    raise GitlabError('Превышено ожидание форка проекта')
                attempts += 1
                time.sleep(0.2)
                forked_project.refresh()
            print(
                f'Форк: {project.name_with_namespace}: ID={project_id} -> '
                f'User: ID={user_id}, '
                f'fork_id={C.BOLD}{forked_project.id}{C.RESET}'
            )
            # print(
            #     f"Сделан форк проекта '{project.name_with_namespace}' "
            #     f'с ID={project_id} для '
            #     f'пользователя c ID={user_id}. ID нового проекта: '
            #     f'{forked_project.id}'
            # )
            return forked_project
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при форке проекта с ID={project_id} '
                f'для пользователя с ID={user_id}: {e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка при форке проекта с ID={project_id} '
                f'для пользователя с ID={user_id}: {e}'
                f'{C.RESET}'
            )
            raise

    @delay
    def set_settings_for_project(self, project: Project, branch_name: str):
        """Устанавливает определенные правила в проекте.

        Args:
            project: Проект.
            branch_name: Название ветки в проекте.
        """
        try:
            project.merge_requests_access_level = 'enabled'
            project.only_allow_merge_if_pipeline_succeeds = True
            project.only_allow_merge_if_all_discussions_are_resolved = True
            project.emails_disabled = True
            project.save()
            project.branches.create({
                'branch': branch_name,
                'ref': 'main',
            })
            print(
                f'Настройка {project.name_with_namespace} ✓'
            )
        except GitlabError as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка настройке проекта с ID={project.id}: '
                f'{e.error_message}'
                f'{C.RESET}'
            )
            raise
        except Exception as e:
            print(
                f'{C.RED}'
                f'Возникла ошибка настройке проекта с ID={project.id}: {e}'
                f'{C.RESET}'
            )
            raise

    @staticmethod
    def get_project_mr(project: Project):
        """Получает список MR в проекте."""
        return project.mergerequests.list(state='all', target_branch='main')

    @staticmethod
    def get_project_pipelines(project: Project):
        """Получает список pipeline в проекте."""
        return project.pipelines.list(get_all=True, sort='desc', per_page=1)
