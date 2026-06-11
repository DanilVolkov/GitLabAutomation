from environs import Env

from graphics.console import ConsoleManager
from infrastructure.gitlab_client import GitLabClient
from infrastructure.logger_client import init_logging
from services.user_service import UserService

if __name__ == '__main__':
    env = Env()
    env.read_env()
    init_logging(
        path='logs/log.log',
        level=env('LOG_LEVEL'),
        rotation='5 MB',
        encoding='utf-8',
        retention=5,
        compression='zip',
    )
    gitlab_client = GitLabClient(
        env('PERSONAL_TOKEN'),
        env('URL'),
        env('DOMAIN'),
        env('DEFAULT_PASSWORD'),
    )
    gitlab_client.connect()  # TODO: удалить

    user_service = UserService(
        gitlab_client,
        list(map(int, env('ADMIN_IDS').split(','))),
    )
    app = ConsoleManager(user_service)
    app.run()

    # print(*glm.get_users(), sep='\n')
    # users = glm.add_users(5)
    # print(*users, sep='\n')
    # print(*glm.get_users(), sep='\n')

    # gl = gitlab.Gitlab(url=env('URL'), private_token=env('PERSONAL_TOKEN'))
    # # glm.create_subgroup('example', 38)
    # groups = glm.get_group_structure()
    # # glm.delete_group(62)
    # for group, subgroups in groups.items():
    #     print(group.full_path)
    #     for subgroup in subgroups:
    #         print(f'    {subgroup}')
    #
    # # print(glm.get_group_members(57))
    # # glm.del_member_from_group(57, 48)
    # # glm.add_member_in_group(57, 48)
    # print(glm.get_projects()[0])
    # # glm.add_group_in_project(1, 56)
    # glm.del_group_from_project(1, 56)
    # groups = gl.groups.list(get_all=True)
    # print(groups)
    #
    #
    # group = gl.groups.get(38)
    # subgroups = group.subgroups.list(get_all=True)
    # print(subgroups)

    # group = gl.groups.get(57)
    # members = group.members.list(get_all=True)
    # print(members)

    # member = group.members.create(
    #     {
    #         'user_id': 48,
    #         'access_level': gitlab.const.AccessLevel.DEVELOPER
    #     }
    # )
