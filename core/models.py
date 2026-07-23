from dataclasses import dataclass
from datetime import datetime

from colorama import Fore, Style
from openpyxl.styles import PatternFill

# TODO: реализовать поиск группы и проекта пользователя (после раннера)


@dataclass
class ColorModel:
    reset: str = Style.RESET_ALL
    blue: str = Fore.LIGHTBLUE_EX
    green: str = Fore.LIGHTGREEN_EX
    yellow: str = Fore.LIGHTYELLOW_EX
    grey: str = Fore.LIGHTBLACK_EX
    red: str = Fore.RED
    bright: str = Style.BRIGHT


@dataclass
class BaseModel:
    id: int
    error_msg: str = None


@dataclass
class UserModel(BaseModel):
    id: int
    username: str = None
    state: str = None
    created_at: datetime = None
    last_activity: datetime | None = None
    highest_role: int | None = None
    sign_in_count: int | None = None


@dataclass
class MemberModel(BaseModel):
    username: str = None
    state: str = None
    access_level: int = None


@dataclass
class BaseGroupModel(BaseModel):
    name: str = None
    full_path: str = None


@dataclass
class SubGroupModel(BaseGroupModel):
    count_members: int = None


@dataclass
class GroupModel(BaseGroupModel):
    count_members: int = None
    subgroups: list[SubGroupModel] = None


@dataclass
class ProjectGroupModel(BaseGroupModel):
    group_access_level: int = None


@dataclass
class ProjectModel(BaseModel):
    name: str = None
    name_with_namespace: str = None


@dataclass
class UserProjectModel(ProjectModel):
    forked_from_project: ProjectModel | None = None


@dataclass
class ProjectStructureModel:
    project: ProjectModel
    members: list[MemberModel]
    groups: list[ProjectGroupModel]


@dataclass
class UserOrderModel:
    full_name: str | None
    user: MemberModel
    homeworks: dict[str, dict[str, str | int]] = None
    error_msg: str = None


@dataclass
class TableColumnsModel:
    full_name: str
    gitlab: str
    homeworks: dict[str, HomeworkModel]


@dataclass
class HomeworkModel:
    name: str = None
    t: str = None
    tasks: dict[int, dict[str, str | int]] = None
    lint: str = None
    mr: str = None
    r: str = None


@dataclass
class ExcelColorModel:
    green = PatternFill(
        start_color='90EE90', end_color='90EE90', fill_type='solid'
    )
    red = PatternFill(
        start_color='FF6B6B', end_color='FF6B6B', fill_type='solid'
    )
    light_yellow = PatternFill(
        start_color='FFFFE0', end_color='FFFFE0', fill_type='solid'
    )
    yellow = PatternFill(
        start_color='FFFF78', end_color='FFFF78', fill_type='solid'
    )
    blue = PatternFill(
        start_color='83CCEB', end_color='83CCEB', fill_type='solid'
    )
