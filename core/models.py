from dataclasses import dataclass
from datetime import datetime

# TODO: реализовать поиск группы и проекта пользователя (после раннера)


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


@dataclass
class ProjectStructureModel:
    project: ProjectModel
    members: list[MemberModel]
    groups: list[dict[str, ProjectGroupModel | list[MemberModel]]]
