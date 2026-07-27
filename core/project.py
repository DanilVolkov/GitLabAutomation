from core.error_msg import ErrorMessage
from core.models import ProjectModel
from infrastructure.gitlab_client import GitLabClient


class Project:
    def __init__(self, gitlab_client: GitLabClient, admin_ids: list[int]):
        self._gitlab_client = gitlab_client
        self.get_error_msg = ErrorMessage().get_error_message
        # self._admin_ids = admin_ids
        self.__cache_projects = None

    def cache_projects(self, *projects):
        """Кеширует проекты."""
        self.__cache_projects = list(projects)
        return len(self.__cache_projects)

    def get_cache_projects(self):
        """Достает проекты из кеша"""
        return self.__cache_projects

    def get_project_info(self, project_id: int) -> ProjectModel:
        """Возвращает информацию о проекте."""
        project = self._gitlab_client.get_project(project_id)
        return ProjectModel(
            id=project.id,
            name=project.name,
            name_with_namespace=project.name_with_namespace,
        )

    def get_projects(self) -> list[ProjectModel]:
        """Возвращает список с ID проектов или ID проекта и ошибкой.
        Если не указать ID проекта - возвращает список со всеми проектами.
        """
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
