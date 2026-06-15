from environs import Env

from core.user_service import UserService
from graphics.console import ConsoleManager
from infrastructure.gitlab_client import GitLabClient
from infrastructure.logger_client import init_logging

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
