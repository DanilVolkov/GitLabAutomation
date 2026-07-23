from environs import Env

from core.user_service import UserService
from graphics.console import ConsoleManager
from infrastructure.gitlab_client import GitLabClient
from infrastructure.logger_client import Logger

if __name__ == '__main__':
    env = Env()
    env.read_env()
    log = Logger(
        path=env('PATH_LOGS'),
        level=env('LOG_LEVEL'),
        rotation='3 MB',
        encoding='utf-8',
        retention=5,
        compression='zip',
    )

    gitlab_client = GitLabClient(
        env('PERSONAL_TOKEN'),
        env('URL'),
        env('DOMAIN'),
        env('DEFAULT_PASSWORD'),
        float(env('DELAY')),
    )
    gitlab_client.connect()

    user_service = UserService(
        gitlab_client,
        list(map(int, env('ADMIN_IDS').split(','))),
        env('STUDENTS_FILE_BASE_PYTHON'),
        env('DEADLINES_FILE_BASE_PYTHON'),
        env('EXCEL_ORDER_BASE_PYTHON'),
    )
    app = ConsoleManager(user_service, log)
    app.run()
