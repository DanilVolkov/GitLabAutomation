from colorama import init
from environs import Env

from core.user_service import UserService
from graphics.console import ConsoleManager
from infrastructure.gitlab_client import GitLabClient

if __name__ == '__main__':
    init(autoreset=True)
    env = Env()
    env.read_env()

    gitlab_client = GitLabClient(
        env('PERSONAL_TOKEN'),
        env('URL'),
        env('DOMAIN'),
        env('DEFAULT_PASSWORD'),
        float(env('DELAY')),
    )
    gitlab_client.connect()

    user_service = UserService(
        gitlab_client, list(map(int, env('ADMIN_IDS').split(',')))
    )
    app = ConsoleManager(user_service)
    app.run()
