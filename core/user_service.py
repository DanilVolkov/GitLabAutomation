import json
import os
import re
from dataclasses import asdict
from datetime import datetime, timezone

from gitlab import GitlabError
from gitlab.v4.objects import User
from loguru import logger
from openpyxl import load_workbook

from core.models import (
    GroupModel,
    MemberModel,
    ProjectGroupModel,
    ProjectModel,
    ProjectStructureModel,
    SubGroupModel,
    UserModel,
    UserOrder,
    UserProjectModel,
)
from graphics.excel_order import ExcelOrder
from infrastructure.gitlab_client import GitLabClient


class UserState:
    MAIN_MENU = 0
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
    PROJECTS_GET_PROJECTS = 41
    PROJECTS_GET_STRUCTURE = 42
    PROJECTS_GET_MEMBERS = 43
    PROJECTS_ADD_GROUP = 44
    PROJECTS_DELETE_GROUP = 45
    PROJECTS_FORK = 46
    ORDER = 5


class UserService:
    def __init__(
        self,
        gitlab_client: GitLabClient,
        admin_ids: list[int],
        path_to_data_students_file: str,
        path_to_deadlines_file: str,
        path_to_excel_order_base_python: str
    ):
        self._gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU
        self._admin_ids = admin_ids
        self._path_to_data_students_file = path_to_data_students_file
        self._path_to_deadlines_file = path_to_deadlines_file
        self._path_to_excel_order_base_python = path_to_excel_order_base_python
        self.__user_cache = None
        self.__cache_projects = None

    def cache_users(self, *users):
        """Кеширует пользователей."""
        users = list(filter(lambda u: u.id not in self._admin_ids, users))
        self.__user_cache = list(users)
        return len(self.__user_cache)

    def get_cache_users(self):
        """Достает пользователей из кеша"""
        return self.__user_cache

    def cache_projects(self, *projects):
        """Кеширует проекты."""
        self.__cache_projects = list(projects)
        return len(self.__cache_projects)

    def get_cache_projects(self):
        """Достает проекты из кеша"""
        return self.__cache_projects

    @staticmethod
    def _get_error_message(error) -> str:
        if isinstance(error, GitlabError):
            return error.error_message
        return str(error)

    def connect_to_gitlab(self):
        """Выполняет подключение к GitLab"""
        self._gitlab_client.connect()

    @staticmethod
    def _convert_user_to_user_model(user: User) -> UserModel:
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

    def get_users(self, *ids) -> list[UserModel]:
        """Возвращает список ID пользователей или ID пользователя и ошибкой.
        Если не указать ID пользователей - возвращает список со всеми
        пользователями.
        """
        if not ids:
            return list(
                map(
                    lambda u: self._convert_user_to_user_model(u),
                    self._gitlab_client.get_users(),
                )
            )

        users = []

        for user_id in ids:
            try:
                user = self._gitlab_client.get_user(user_id)
                users.append(self._convert_user_to_user_model(user))
            except Exception as e:
                error_msg = self._get_error_message(e)
                users.append(UserModel(id=user_id, error_msg=error_msg))
        return users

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

    def get_group_structure(self) -> list[GroupModel]:
        """Возвращает структуру группы (включая подгруппы).
        Вложенность подгрупп - 1."""
        return [
            GroupModel(
                id=group.id,
                name=group.name,
                full_path=group.full_path,
                count_members=len(self.get_group_members(group.id)),
                subgroups=list(
                    map(
                        lambda sg: SubGroupModel(
                            id=sg.id,
                            name=sg.name,
                            full_path=sg.full_path,
                            count_members=len(self.get_group_members(sg.id)),
                        ),
                        subgroups,
                    )
                ),
            )
            for group, subgroups in self._gitlab_client.get_group_structure().items()  # noqa E501
        ]

    def create_group(
        self, group_name: str, parent_group_id: int = None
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
                count_members=len(self.get_group_members(subgroup.id)),
            )

        group = self._gitlab_client.create_group(group_name)
        return GroupModel(
            id=group.id,
            name=group.name,
            full_path=group.full_path,
            count_members=len(self.get_group_members(group.id)),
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
            error_msg = self._get_error_message(e)
            return GroupModel(id=group_id, error_msg=error_msg)

    def get_group(self, group_id: int) -> GroupModel:
        """Возвращает информацию о группе.
        Если ошибки при получении группы нет, то возвращает ID группы.
        Если ошибка есть - возвращает ID группы с информацией об
        ошибке."""
        try:
            group = self._gitlab_client.get_group(group_id)
            return GroupModel(
                id=group.id,
                name=group.name,
                full_path=group.full_path,
                count_members=len(self.get_group_members(group.id)),
            )
        except Exception as e:
            error_msg = self._get_error_message(e)
            return GroupModel(id=group_id, error_msg=error_msg)

    def get_group_members(self, group_id: int) -> list[MemberModel]:
        """Возвращает пользователей группы по её ID"""
        group_members = self._gitlab_client.get_group_members(group_id)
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
        return self._update_users(
            user_ids, self._gitlab_client.add_member_in_group, group_id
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
        return self._update_users(
            user_ids, self._gitlab_client.del_member_from_group, group_id
        )

    def get_projects(self, *ids) -> list[ProjectModel]:
        """Возвращает список с ID проектов или ID проекта и ошибкой.
        Если не указать ID проекта - возвращает список со всеми проектами.
        """
        if not ids:
            return list(
                map(
                    lambda p: ProjectModel(
                        id=p.id,
                        name=p.name,
                        name_with_namespace=p.name_with_namespace,
                    ),
                    self._gitlab_client.get_projects(),
                )
            )

        projects = []

        for project_id in ids:
            try:
                project = self._gitlab_client.get_project(project_id)
                projects.append(ProjectModel(id=project.id, name=project.name))
            except Exception as e:
                error_msg = self._get_error_message(e)
                projects.append(
                    ProjectModel(id=project_id, error_msg=error_msg)
                )
        return projects

    def get_project_members(
        self, project_id: int
    ) -> dict[str, list[MemberModel | ProjectGroupModel]]:
        results = {'members': [], 'groups': []}

        for key, values in self._gitlab_client.get_project_members(
            project_id
        ).items():
            if key == 'members':
                results['members'].extend(
                    MemberModel(
                        id=member.id,
                        username=member.username,
                        state=member.state,
                        access_level=member.access_level,
                    )
                    for member in values
                )
            else:
                results['groups'].extend(
                    ProjectGroupModel(
                        id=group['group_id'],
                        name=group['group_name'],
                        full_path=group['group_full_path'],
                        group_access_level=group['group_access_level'],
                    )
                    for group in values
                )
        return results

    def get_projects_structure(self) -> list[ProjectStructureModel]:
        """Возвращает список проектов с участниками проекта, группами и
        участниками групп.
        """
        results = []
        for project in self.get_projects():
            project_members = self.get_project_members(project.id)
            results.append(
                ProjectStructureModel(
                    project=project,
                    members=project_members['members'],
                    groups=project_members['groups'],
                )
            )
        return results

    def _update_group_in_projects(
        self,
        group_id: int,
        project_ids: list[int],
        func,
        access_level: int | None = None,
    ) -> list[ProjectModel]:
        """Обновляет группы в проекте.

        Args:
            group_id: ID группы.
            project_ids: ID проектов.
            func: Функция для обновления.

        Returns:
            Список id проектов.
            Если ошибки при обновлении проекта нет, то возвращает ID проекта.
            Если ошибка есть - возвращает ID проекта с информацией об ошибке.
        """
        projects = []
        for project_id in project_ids:
            try:
                if access_level:
                    func(group_id, project_id, access_level)
                else:
                    func(group_id, project_id)
                projects.append(ProjectModel(id=project_id))
            except Exception as e:
                error_msg = self._get_error_message(e)
                projects.append(
                    ProjectModel(id=project_id, error_msg=error_msg)
                )
        return projects

    def add_group_in_projects(
        self, group_id: int, project_ids: list[int], access_level: int
    ) -> list[ProjectModel]:
        """Добавляет группу в проекты.

        Args:
            group_id: ID группы.
            project_ids: ID проектов.

        Returns:
            Список id проектов.
            Если ошибки при добавлении группы в проект нет, то возвращает ID
            проекта.
            Если ошибка есть - возвращает ID проекта с информацией об ошибке.
        """
        return self._update_group_in_projects(
            group_id,
            project_ids,
            self._gitlab_client.add_group_in_project,
            access_level,
        )

    def del_group_from_project(
        self, group_id: int, project_ids: list[int]
    ) -> list[ProjectModel]:
        """

        Args:
            group_id: ID группы.
            project_ids: ID проектов.

        Returns:
            Список id проектов.
            Если ошибки при удалении группы из проекта нет, то возвращает ID
            проекта.
            Если ошибка есть - возвращает ID проекта с информацией об ошибке.

        """
        return self._update_group_in_projects(
            group_id, project_ids, self._gitlab_client.del_group_from_project
        )

    def fork_project_to_users(
        self, project_id: int, user_ids: list[int], branch_name: str
    ) -> list[tuple[ProjectModel, int]]:
        """Форкает проект для пользователей.

        Args:
            project_id: ID проекта.
            user_ids: ID пользователей.
            branch_name: Название ветки в форкнутом проекте.

        Returns:
            Список id форкнутых проектов.
        """
        forked_projects = []
        for user_id in user_ids:
            try:
                forked_project = self._gitlab_client.fork_project(
                    project_id, user_id
                )
                self._gitlab_client.set_settings_for_project(
                    forked_project.id, branch_name
                )
                forked_projects.append((
                    ProjectModel(id=forked_project.id),
                    user_id,
                ))
            except Exception as e:
                error_msg = self._get_error_message(e)
                forked_projects.append((
                    ProjectModel(id=0, error_msg=error_msg),
                    user_id,
                ))
        return forked_projects

    def _get_data_students(self) -> dict:
        if not os.path.exists(self._path_to_data_students_file):
            raise FileNotFoundError(
                f'Файл {self._path_to_data_students_file} не найден'
            )

        try:
            wb = load_workbook(
                self._path_to_data_students_file,
                data_only=True,
                read_only=True,
            )
            ws = wb.active
            students_mapping = {}

            for row in ws.iter_rows(min_row=2, values_only=True):
                full_name = row[0]
                username = row[1]
                if full_name and username:
                    full_name = str(full_name).strip()
                    username = str(username).strip()
                    students_mapping[username] = full_name

            return students_mapping
        except Exception as e:
            logger.error(e)
        finally:
            wb.close()

    def _get_deadlines(self) -> dict[str, datetime]:
        if not os.path.exists(self._path_to_deadlines_file):
            raise FileNotFoundError(
                f'Файл {self._path_to_deadlines_file} не найден'
            )

        try:
            wb = load_workbook(
                self._path_to_deadlines_file,
                data_only=True,
                read_only=True,
            )
            ws = wb.active
            deadline_mapping = {}

            for row in ws.iter_rows(min_row=2, values_only=True):
                hw = row[0]
                deadline = row[1]
                if hw and deadline:
                    hw = str(hw).strip()
                    deadline_mapping[hw] = deadline

            return deadline_mapping
        except Exception as e:
            logger.error(e)
        finally:
            wb.close()

    def _analyze_homeworks(self, hw_projects, user_order):
        task_pattern = re.compile(r'[(\d+)]')

        hw_deadlines = self._get_deadlines()

        for p in hw_projects:
            try:
                project_name = p.name.lower().split()[-1]
                user_order.homeworks[project_name] = {  # noqa
                    't': None,
                    'lint': None,
                    'mr': None,
                }

                logger.debug(f'Анализ "{p.name}"...')

                mrs = p.mergerequests.list(
                    state='all', target_branch='main'
                )
                latest_mr = None
                if mrs:
                    latest_mr = mrs[0]

                pipelines = p.pipelines.list(
                    get_all=True, sort='desc', per_page=1
                )
                latest_pipeline = None
                if pipelines:
                    latest_pipeline = pipelines[0]

                logger.debug(
                    f'  MR: {latest_mr.state if latest_mr else None}'
                )
                logger.debug(
                    f'  Pipeline: '
                    f'{
                    latest_pipeline.status
                    if latest_pipeline
                    else None
                    }'
                )

                if latest_mr:
                    user_order.homeworks[project_name]['mr'] = (
                        latest_mr.state
                    )

                if latest_pipeline:
                    jobs = latest_pipeline.jobs.list(all=True)
                    filtered_jobs = list(
                        filter(
                            lambda j: (
                                    'tests' in j.name or 'lint' in j.name
                            ),
                            jobs,
                        )
                    )

                    for filtered_job in filtered_jobs:
                        if 'tests' in filtered_job.name:
                            match = task_pattern.search(
                                filtered_job.name
                            )
                            if match:
                                task_number = match.group()
                                user_order.homeworks[project_name][
                                    task_number
                                ] = filtered_job.status
                            else:
                                logger.warning(
                                    f'Номер дз не распознан: '
                                    f'{filtered_job.name}'
                                )
                        if 'lint' in filtered_job.name:
                            user_order.homeworks[project_name][
                                'lint'
                            ] = filtered_job.status
                        logger.debug(
                            f'  {filtered_job.name} | '
                            f'{filtered_job.status}'
                        )

                if (
                        latest_mr
                        and latest_mr.state in ['opened', 'merged']
                        and latest_pipeline
                        and latest_pipeline.status == 'success'
                ):
                    pipeline_datetime = datetime.fromisoformat(
                        latest_pipeline.created_at
                    )
                    hw_deadline = hw_deadlines.get(project_name)
                    if hw_deadline:
                        if pipeline_datetime <= hw_deadline.replace(
                                tzinfo=timezone.utc
                        ):
                            user_order.homeworks[project_name]['t'] = 1
                        else:
                            user_order.homeworks[project_name]['t'] = 0

            except Exception as e:
                user_order.error_msg = str(e)
                logger.error(str(e))

    def _create_excel_order(self):
        excel_order = ExcelOrder(self._path_to_excel_order_base_python)
        excel_order.backup()
        excel_order.load()
        excel_order.define_columns()





    def generate_order(self, group_id: int, course: int):
        # TODO: добавить путь к файлам в зависимости от курса
        # members = self.get_group_members(group_id)
        # members = list(filter(lambda m: m.id not in self._admin_ids, members))
        # logger.debug(f'Кол-во полученных студентов в группе: {len(members)}')
        # students_mapping = self._get_data_students()
        # logger.debug(
        #     f'Кол-во полученных студентов из файла: {len(students_mapping)}'
        # )
        #
        # gitlab_usernames = {member.username for member in members}
        # mapping_usernames = set(students_mapping.keys())
        #
        # if len(gitlab_usernames) != len(mapping_usernames):
        #     diff = gitlab_usernames ^ mapping_usernames
        #     logger.warning(
        #         'Обнаружено несовпадение студентов между файлом и группой:\n'
        #         f'{"\n".join(diff)}'
        #     )
        #
        # filter_members = list(
        #     filter(lambda m: m.username in mapping_usernames, members)
        # )
        # project_pattern = re.compile(r'base python hw\d+', re.IGNORECASE)
        #
        # results: list[UserOrder] = []
        #
        # for user in filter_members:
        #     user_order = UserOrder(
        #         full_name=students_mapping.get(user.username),
        #         user=user,
        #         homeworks={}
        #     )
        #     try:
        #         logger.debug(
        #             f'Получение проектов пользователя {user.username}...'
        #         )
        #         projects = self._gitlab_client.get_user_projects(user.id)
        #         hw_projects = list(
        #             filter(lambda p: project_pattern.match(p.name), projects)
        #         )
        #         logger.debug(
        #             f'Получено {len(projects)} проектов. '
        #             f'Из них {len(hw_projects)} дз'
        #         )
        #
        #         self._analyze_homeworks(hw_projects, user_order)
        #
        #         results.append(user_order)
        #
        #         with open('data/users_order.json', 'w', encoding='utf-8') as f:
        #             json.dump(
        #                 [asdict(user) for user in results],
        #                 f,
        #                 ensure_ascii=False,
        #                 indent=4,
        #             )
        #
        #     except Exception as e:
        #         logger.error(str(e))

        self._create_excel_order()
