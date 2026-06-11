from gitlab import GitlabGetError
from gitlab.v4.objects import Group, GroupMember, GroupSubgroup, Project, User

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
    PROJECTS_GET_PROJECTS = 41
    PROJECTS_GET_STRUCTURE = 42
    PROJECTS_GET_MEMBERS = 43
    PROJECTS_ADD_GROUP = 44
    PROJECTS_DELETE_GROUP = 45


class UserService:
    def __init__(self, gitlab_client: GitLabClient, admin_ids: list[int]):
        self._gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU
        self._admin_ids = admin_ids
        self.__user_cache = None

    def cache_users(self, *users):
        """Кеширует пользователей."""
        users = list(filter(lambda u: u.id not in self._admin_ids, users))
        self.__user_cache = list(users)
        return len(self.__user_cache)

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

    def _update_users(self, users, func, group_id=None):
        results = []
        users = list(filter(lambda u: u.id not in self._admin_ids, users))
        for user in users:
            try:
                func(user) if group_id is None else func(group_id, user)
                results.append({'user': user, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                results.append({'user': user, 'error': e_msg})
        return results

    def del_users(self, users: list[User | str]):
        return self._update_users(users, self._gitlab_client.del_user)

    def block_users(self, users: list[User]):
        return self._update_users(users, self._gitlab_client.block_user)

    def unblock_users(self, users: list[User]):
        return self._update_users(users, self._gitlab_client.unblock_user)

    def get_group_structure(self) -> dict[Group, list[Group]]:
        return self._gitlab_client.get_group_structure()

    def create_group(
        self, group_name: str, parent_group_id: int = None
    ) -> Group | GroupSubgroup:
        if parent_group_id:
            return self._gitlab_client.create_subgroup(
                group_name, parent_group_id
            )
        return self._gitlab_client.create_group(group_name)

    def delete_group(self, group: Group):
        self._gitlab_client.delete_group(group)

    def get_group(self, group_id: int) -> Group:
        return self._gitlab_client.get_group(group_id)

    def get_group_members(self, group_id: int) -> list[GroupMember]:
        return self._gitlab_client.get_group_members(group_id)

    def add_members_to_group(self, users: list[User], group_id):
        return self._update_users(
            users, self._gitlab_client.add_member_in_group, group_id
        )

    def del_members_from_group(self, users: list[User], group_id):
        return self._update_users(
            users, self._gitlab_client.del_member_from_group, group_id
        )

    def get_projects(self, *ids):
        """Возвращает список словарей с проектом или его id и ошибкой.
        Если не указать ID проекта - возвращает список со всеми проектами.
        """
        if not ids:
            return self._gitlab_client.get_projects()

        projects = []

        for id in ids:
            try:
                project = self._gitlab_client.get_project(id)
                projects.append({'project': project, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                projects.append({'project': id, 'error': e_msg})
        return projects

    def get_project_members(self, project_id: int) -> dict[str, object]:
        return self._gitlab_client.get_project_members(project_id)

    def get_projects_structure(self) -> dict[Project, dict[str, list]]:
        """Возвращает словарь проектов с группами, участниками групп и
        участниками проекта."""
        results = {}
        for project in self.get_projects():
            project_members = self.get_project_members(project.id)
            project_members['groups'] = list(
                map(
                    lambda g: {
                        'project_group': g,
                        'members_group': self.get_group_members(g['group_id']),
                    },
                    project_members['groups'],
                )
            )
            results[project] = project_members
        return results

    def _update_group_in_projects(
        self, group: Group, projects: list[Project], func
    ):
        results = []
        for project in projects:
            try:
                func(group, project)
                results.append({'project': project, 'error': None})
            except Exception as e:
                e_msg = self._get_error_message(e)
                results.append({'project': project, 'error': e_msg})
        return results

    def add_group_in_projects(self, group: Group, projects: list[Project]):
        return self._update_group_in_projects(
            group, projects, self._gitlab_client.add_group_in_project
        )

    def del_group_from_project(self, group: Group, projects: list[Project]):
        return self._update_group_in_projects(
            group, projects, self._gitlab_client.del_group_from_project
        )
