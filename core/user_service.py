from environs import Env

from core.enums import UserState
from core.group import Group
from core.order import Order
from core.project import Project
from core.user import User
from infrastructure.gitlab_client import GitLabClient


class UserService(User, Group, Project, Order):
    def __init__(
        self,
        gitlab_client: GitLabClient,
        admin_ids: list[int],
    ):
        User.__init__(self, gitlab_client, admin_ids)
        Group.__init__(self, gitlab_client, admin_ids)
        Project.__init__(self, gitlab_client)
        Order.__init__(self, gitlab_client, admin_ids)
        self._gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU

    def connect_to_gitlab(self):
        """Выполняет подключение к GitLab"""
        self._gitlab_client.connect()

    def set_course_order(self, course: int):
        env = Env()
        env.read_env()
        match course:
            case 1:
                self.set_paths(
                    students_path=env('STUDENTS_FILE_BASE_PYTHON'),
                    deadlines_path=env('DEADLINES_FILE_BASE_PYTHON'),
                    excel_order_path=env('EXCEL_ORDER_BASE_PYTHON'),
                )
