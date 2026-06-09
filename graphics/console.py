from datetime import datetime

from colorama import Fore, Style, init
from gitlab import GitlabGetError

from services.user_service import UserService, UserState


class ConsoleManager:
    """Консольный интерфейс."""

    def __init__(self, user_service: UserService):
        self._user_service = user_service
        self.__user_cache = None
        init(autoreset=True)

    def show_main_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню:')
        print('  1. Подключение к gitlab')
        print('  2. Пользователи')
        print('  3. Группы')
        print('  4. Проекты')
        print('  5. Выйти')
        print()
        choice = int(input('> '))

        match choice:
            case 1:
                self._user_service.state = UserState.CONNECTION
            case 2:
                self._user_service.state = UserState.USERS
            case 3:
                self._user_service.state = UserState.GROUPS
            case 4:
                self._user_service.state = UserState.PROJECTS
            case 5:
                exit()

    def show_connection_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню -> Подключение к gitlab:')
        print('Выбери способ подключения:')
        print('  1. По токену')
        print('  0. Назад')
        print()
        choice = int(input('> '))

        match choice:
            case 0:
                self._user_service.state = UserState.MAIN_MENU
            case 1:
                self._user_service.gitlab_client.connect()
                print(f'{Style.BRIGHT}{Fore.LIGHTGREEN_EX}Подключен')
                self._user_service.state = UserState.MAIN_MENU

    def show_users_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню -> Пользователи:')
        print('  1. Получить пользователя')
        print('  2. Получить список пользователей')
        print('  3. Создать пользователей')
        print('  4. Удалить пользователей')
        print('  5. Блокировать пользователей')
        print('  6. Разблокировать пользователей')
        print('  0. Назад')
        print()
        choice = int(input('> '))

        match choice:
            case 0:
                self._user_service.state = UserState.MAIN_MENU
            case 1:
                self._user_service.state = UserState.USERS_GET_USER
            case 2:
                self._user_service.state = UserState.USERS_GET_USERS
            case 3:
                self._user_service.state = UserState.USERS_CREATE_USER
            case 4:
                self._user_service.state = UserState.USERS_DELETE_USER
            case 5:
                self._user_service.state = UserState.USERS_BLOCK_USER
            case 6:
                self._user_service.state = UserState.USERS_UNBLOCK_USER

    def show_user(self):
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Получить пользователя:'
        )
        print('Введите ID пользователя:')
        print('  0. Назад')
        print()
        choice = int(input('> '))

        if choice == 0:
            self._user_service.state = UserState.USERS
            return

        user = self._user_service.gitlab_client.get_user(choice)

        print()
        print(f'{Style.BRIGHT}Информация:')
        print(f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{user.id}')
        print(
            f'  {Fore.LIGHTBLUE_EX}Username: {Style.RESET_ALL}{user.username}'
        )
        print(f'  {Fore.LIGHTBLUE_EX}State: {Style.RESET_ALL}{user.state}')
        created_at = datetime.fromisoformat(user.created_at)
        print(
            f'  {Fore.LIGHTBLUE_EX}Created at: {Style.RESET_ALL}'
            f'{created_at.strftime("%d.%m.%Y %H:%M:%S")}'
        )
        last_activity_on = (
            datetime.strptime(user.last_activity_on, '%Y-%m-%d').strftime(
                '%d.%m.%Y'
            )
            if user.last_activity_on
            else '-'
        )
        print(
            f'  {Fore.LIGHTBLUE_EX}Last activity on: {Style.RESET_ALL}'
            f'{last_activity_on}'
        )
        print(
            f'  {Fore.LIGHTBLUE_EX}Highest role: {Style.RESET_ALL}'
            f'{user.highest_role}'
        )
        print(
            f'  {Fore.LIGHTBLUE_EX}Sign in count: {Style.RESET_ALL}'
            f'{user.sign_in_count}'
        )
        print(f'  {Fore.LIGHTBLUE_EX}Created by:')
        print(f'    {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{user.id}')
        print(
            f'    {Fore.LIGHTBLUE_EX}Username: {Style.RESET_ALL}'
            f'{user.username}'
        )

    def show_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Получить пользователей:'
        )
        users = self._user_service.gitlab_client.get_users()
        for user in users:
            color = Fore.LIGHTBLUE_EX if user.state == 'active' else Fore.RED
            print(
                f'  {color}ID: {Style.RESET_ALL}{user.id};'
                f'  {color}Username: {Style.RESET_ALL}'
                f'{user.username};'
                f'  {color}State: {Style.RESET_ALL}{user.state}.'
            )

    def create_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Создать пользователя:'
        )
        print('Введите кол-во пользователей:')
        user_count = int(input('> '))
        print()
        print('Создание пользователей...')
        users = self._user_service.gitlab_client.add_users(user_count)
        print(
            f'{Style.BRIGHT}{Fore.LIGHTGREEN_EX}Созданы пользователи '
            f'({len(users)}):'
        )
        for user in users:
            print(
                f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{user.id};'
                f'  {Fore.LIGHTBLUE_EX}Username: {Style.RESET_ALL}'
                f'{user.username}.'
            )
        print()
        print('Скопировать пользователей? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            self.__user_cache = users

    def _update_users(self, word1, word2, word3, word4, word5, state, func):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'{word1} пользователей:'
        )
        print('Введите ID пользователей через пробел:')
        if self.__user_cache:
            print(f'  -1. {word2} скопированных пользователей')
        print('  0. Назад')
        print()
        users_id = input('> ')
        print()
        print(f'{word3} пользователей...')

        if users_id == '0':
            self._user_service.state = UserState.USERS
            return

        if users_id == '-1':
            if self.__user_cache is None:
                print(f'{Fore.RED}Нет скопированных пользователей')
                self._user_service.state = state
                return
            users = self.__user_cache
        else:
            users, errors = self._user_service.get_users_from_ids(
                list(map(int, users_id.split()))
            )
            if errors:
                for error in errors:
                    print(f'{Fore.RED}Пользователь с ID={error} не найден')
                self._user_service.state = state
                return

        success, errors = func(users)
        for user in success:
            print(
                f'{Fore.LIGHTGREEN_EX}Пользователь {user.username} '
                f'({user.id}) {word4}'
            )
        for user, error in errors:
            print(
                f'{Fore.RED}  При {word5} пользователя {user.username}'
                f' ({user.id}) произошла ошибка: {error}'
            )

    def delete_users(self):
        self._update_users(
            word1='Удалить',
            word2='Удалить',
            word3='Удаление',
            word4='удален',
            word5='удалении',
            state=UserState.USERS_DELETE_USER,
            func=self._user_service.del_users,
        )

    def block_users(self):
        self._update_users(
            word1='Блокировка',
            word2='Блокировать',
            word3='Блокировка',
            word4='заблокирован',
            word5='блокировке',
            state=UserState.USERS_BLOCK_USER,
            func=self._user_service.block_users,
        )

    def unblock_users(self):
        self._update_users(
            word1='Разблокировка',
            word2='Разблокировать',
            word3='Разблокировка',
            word4='разблокирован',
            word5='разблокировке',
            state=UserState.USERS_UNBLOCK_USER,
            func=self._user_service.unblock_users,
        )

    def show_groups_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню -> Группы:')
        print('  1. Получить структуру групп')
        print('  2. Создать группу')
        print('  3. Создать подгруппу')
        print('  4. Удалить группу')
        print('  5. Получить участников')
        print('  6. Добавить участников')
        print('  7. Удалить участников')
        print('  0. Назад')
        print()
        choice = int(input('> '))

        match choice:
            case 0:
                self._user_service.state = UserState.MAIN_MENU
            case 1:
                self._user_service.state = UserState.GROUPS_GET_STRUCTURE
            case 2:
                self._user_service.state = UserState.GROUPS_CREATE
            case 3:
                self._user_service.state = UserState.GROUPS_CREATE_SUBGROUP
            case 4:
                self._user_service.state = UserState.GROUPS_DELETE
            case 5:
                self._user_service.state = UserState.GROUPS_GET_MEMBERS
            case 6:
                self._user_service.state = UserState.GROUPS_ADD_MEMBER
            case 7:
                self._user_service.state = UserState.GROUPS_DELETE_MEMBER

    def show_group_structure(self):
        pass

    def run(self):
        while True:
            try:
                match self._user_service.state:
                    case UserState.MAIN_MENU:
                        self.show_main_menu()
                    case UserState.CONNECTION:
                        self.show_connection_menu()
                    case UserState.USERS:
                        self.show_users_menu()
                    case UserState.USERS_GET_USER:
                        self.show_user()
                    case UserState.USERS_GET_USERS:
                        self.show_users()
                    case UserState.USERS_CREATE_USER:
                        self.create_users()
                    case UserState.USERS_DELETE_USER:
                        self.delete_users()
                    case UserState.USERS_BLOCK_USER:
                        self.block_users()
                    case UserState.USERS_UNBLOCK_USER:
                        self.unblock_users()
                    case UserState.GROUPS:
                        self.show_groups_menu()
            except GitlabGetError as e:
                print(f'{Fore.RED}Ошибка: {e.error_message}')
            except Exception as e:
                print(f'{Fore.RED}Ошибка: {e}')
