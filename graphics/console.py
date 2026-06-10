from datetime import datetime

from colorama import Fore, Style, init
from gitlab import GitlabGetError
from gitlab.v4.objects import GroupMember, User

from services.user_service import UserService, UserState


class ConsoleManager:
    """Консольный интерфейс."""

    def __init__(self, user_service: UserService):
        self._user_service = user_service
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
                self._user_service.connect_to_gitlab()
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
        self._user_service.state = UserState.USERS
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
            return

        user = self._user_service.get_users(choice)[0]
        if user['error']:
            print(f'{Fore.RED}При получении пользователя произошла ошибка: '
                  f'{user['error']}')
            self._user_service.state = UserState.USERS_GET_USER
            return
        user= user['user']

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

    def show_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Получить пользователей:'
        )
        users = self._user_service.get_users()

        for user in users:
            color = Fore.LIGHTBLUE_EX if user.state == 'active' else Fore.RED
            print(
                f'  {color}ID: {Style.RESET_ALL}{user.id}, '
                f'{color}Username: {Style.RESET_ALL}'
                f'{user.username}, '
                f'{color}State: {Style.RESET_ALL}{user.state}'
            )

    def create_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Создать пользователя:'
        )
        print('Введите кол-во пользователей:')
        count_users = int(input('> '))
        print()
        print(f'{Fore.LIGHTBLACK_EX}Создание пользователей...')
        users = self._user_service.create_users(count_users)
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
            self._user_service.cache_users(*users)
            print(f'{Fore.LIGHTGREEN_EX}Кол-во скопированных пользователей: {len(users)}')

    def _update_users(self, word1, word2, word3, word4, word5, state, func):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'{word1} пользователей:'
        )
        print('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            print(f'  -1. {word2} скопированных пользователей')
        print('  0. Назад')
        print()
        users_id = input('> ')
        print()
        print(f'{Fore.LIGHTBLACK_EX}{word3} пользователей...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{Fore.RED}Нет скопированных пользователей')
                self._user_service.state = state
                return
            users = self._user_service.get_cache_users()
        else:
            results = self._user_service.get_users(
                *map(int, users_id.split())
            )
            users = []
            is_error = False
            for user in results:
                users.append(user['user'])
                if user['error']:
                    is_error = True
                    print(f'{Fore.RED}Произошла ошибка: {user['error']}')
            if is_error:
                self._user_service.state = state
                return

        results = func(users)
        for result in results:
            user = result['user']
            if result['error']:
                print(
                    f'{Fore.RED}  При {word5} пользователя {user.username}'
                    f' ({user.id}) произошла ошибка: {user['error']}'
                )
            else:
                print(
                    f'{Fore.LIGHTGREEN_EX}Пользователь {user.username} '
                    f'({user.id}) {word4}'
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
        print('  2. Создать группу/подгруппу')
        print('  3. Удалить группу/подгруппу')
        print('  4. Получить участников')
        print('  5. Добавить участников')
        print('  6. Удалить участников')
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
                self._user_service.state = UserState.GROUPS_DELETE
            case 4:
                self._user_service.state = UserState.GROUPS_GET_MEMBERS
            case 5:
                self._user_service.state = UserState.GROUPS_ADD_MEMBER
            case 6:
                self._user_service.state = UserState.GROUPS_DELETE_MEMBER

    def show_group_structure(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Получить структуру групп:'
        )
        print(f'{Fore.LIGHTBLACK_EX}Получение структуры групп...')
        groups = self._user_service.get_group_structure()

        max_length_id = max(map(lambda x: len(str(x.id)), groups.keys()))
        max_length_name = max(map(lambda x: len(x.name), groups.keys()))

        subgroups_info = [
            (len(str(subgroup.id)), len(subgroup.name))
            for subgroups in groups.values()
            for subgroup in subgroups
        ]
        max_subgroup_length_id = max(
            subgroups_info, key=lambda x: x[0], default=(0, 0)
        )[0]
        max_subgroup_length_name = max(
            subgroups_info, key=lambda x: x[1], default=(0, 0)
        )[1]
        for group, subgroups in groups.items():
            print(f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}'
                  f'{group.id:<{max_length_id + 1}}| '
                  f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}'
                  f'{group.name:<{max_length_name + 1}}| '
                  f'{Fore.LIGHTBLUE_EX}Count members: {Style.RESET_ALL}'
                  f'{len(group.members.list(get_all=True))}.')
            for subgroup in subgroups:
                print(f'    -> {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}'
                      f'{subgroup.id:<{max_subgroup_length_id + 1}}| '
                      f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}'
                      f'{subgroup.name:<{max_subgroup_length_name + 1}}| '
                      f'{Fore.LIGHTBLUE_EX}Count members: {Style.RESET_ALL}'
                      f'{len(subgroup.members.list(get_all=True))}.')

    # TODO: доделать добавление в группу здесь (в user_service и gitlab уже готово), совместить с _update_users
    def _update_group_members(self, word1, word2, word3, word4, word5, state, func):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'{word1} участников:'
        )
        print('Введите ID участников через пробел:')
        if self._user_service.get_cache_users():
            print(f'  -1. {word2} скопированных участников')
        print('  0. Назад')
        print()
        users_id = input('> ')
        print()
        print(f'{Fore.LIGHTBLACK_EX}{word3} участников...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{Fore.RED}Нет скопированных участников')
                self._user_service.state = state
                return
            users = self._user_service.get_cache_users()
        else:
            results = self._user_service.get_users(
                *map(int, users_id.split())
            )
            users = []
            is_error = False
            for user in results:
                users.append(user['user'])
                if user['error']:
                    is_error = True
                    print(f'{Fore.RED}Произошла ошибка: {user['error']}')
            if is_error:
                self._user_service.state = state
                return

        results = func(users)
        for result in results:
            user = result['user']
            if result['error']:
                print(
                    f'{Fore.RED}  При {word5} участника {user.username}'
                    f' ({user.id}) произошла ошибка: {user['error']}'
                )
            else:
                print(
                    f'{Fore.LIGHTGREEN_EX}Участник {user.username} '
                    f'({user.id}) {word4}'
                )

    def create_group(self):
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Создать группу/подгруппу:'
        )
        print('Введите название группы:')
        print('  0. Назад')
        group_name = input('> ')

        if group_name == '0':
            self._user_service.state = UserState.GROUPS
            return

        print('Введите id родительской группы или поставьте прочерк (-):')
        parent_group_id = input('> ')

        if parent_group_id == '-':
            group = self._user_service._gitlab_client.create_group(group_name)
            print(
                f'{Fore.LIGHTGREEN_EX}Создана группа: {Style.RESET_ALL}'
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{group.id}, '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{group.name}'
            )
        else:
            group = self._user_service._gitlab_client.create_subgroup(group_name, int(parent_group_id))
            print(
                f'{Fore.LIGHTGREEN_EX}Создана подгруппа: {Style.RESET_ALL}'
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{group.id}, '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{group.full_path}'
            )

        self._user_service.state = UserState.GROUPS

    def delete_group(self):
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Удалить группу/подгруппу:'
        )
        print('Введите id группы/подгруппы для удаления:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            self._user_service.state = UserState.GROUPS
            return

        self._user_service._gitlab_client.delete_group(group_id)
        print(f'{Fore.LIGHTGREEN_EX}Группа удалена')

        self._user_service.state = UserState.GROUPS

    def get_group_members(self):
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Получить участников:'
        )
        print('Введите id группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            self._user_service.state = UserState.GROUPS
            return

        members = self._user_service._gitlab_client.get_group_members(group_id)

        for member in members:
            print(
                f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{member.id}, '
                f'{Fore.LIGHTBLUE_EX}Username: {Style.RESET_ALL}'
                f'{member.username}'
            )
        print()
        print('Скопировать участников? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            self.__user_cache = members
            print(f'{Fore.LIGHTGREEN_EX}Кол-во скопированных участников: '
                  f'{len(members)}')
        self._user_service.state = UserState.GROUPS

    def add_members_to_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Добавление участников:'
        )
        print('Введите ID участников через пробел:')
        if self.__user_cache:
            print(f'  -1. Добавить скопированных участников')
        print('  0. Назад')
        print()
        users_id = input('> ')
        print()
        print(f'{Fore.LIGHTBLACK_EX}Добавление участников...')

        if users_id == '0':
            self._user_service.state = UserState.GROUPS
            return

        if users_id == '-1':
            if self.__user_cache is None:
                print(f'{Fore.RED}Нет скопированных участников')
                self._user_service.state = UserState.GROUPS_ADD_MEMBER
                return
            users = self.__user_cache
        else:
            users, errors = self._user_service.get_users_from_ids(
                list(map(int, users_id.split()))
            )
            if errors:
                for error in errors:
                    print(f'{Fore.RED}Пользователь с ID={error} не найден')
                self._user_service.state = UserState.GROUPS_ADD_MEMBER
                return

        success, errors = self._user_service.add_members()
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
                    case UserState.GROUPS_GET_STRUCTURE:
                        self.show_group_structure()
                    case UserState.GROUPS_CREATE:
                        self.create_group()
                    case UserState.GROUPS_DELETE:
                        self.delete_group()
                    case UserState.GROUPS_GET_MEMBERS:
                        self.get_group_members()
                    case UserState.GROUPS_ADD_MEMBER:
                        self.add_members_to_group()
            except GitlabGetError as e:
                print(f'{Fore.RED}Ошибка: {e.error_message}')
            except Exception as e:
                print(f'{Fore.RED}Ошибка: {e}')
