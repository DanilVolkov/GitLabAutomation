from datetime import datetime

from colorama import Fore, Style, init
from gitlab import GitlabGetError

from core.user_service import UserService, UserState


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
            case _:
                print(f'{Fore.RED}Непонятная команда')
                self._user_service.state = UserState.MAIN_MENU

    def show_connection_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню -> Подключение к gitlab:')
        print('Выбери способ подключения:')
        print('  1. По токену')
        print('  0. Назад')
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
            case _:
                print(f'{Fore.RED}Непонятная команда')
                self._user_service.state = UserState.USERS

    def show_user(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Получить пользователя:'
        )
        print('Введите ID пользователя:')
        print('  0. Назад')
        user_id = int(input('> '))

        if user_id == 0:
            return

        user = self._user_service.get_users(user_id)[0]
        if user['error']:
            print(
                f'{Fore.RED}При получении пользователя произошла ошибка: '
                f'{user["error"]}'
            )
            self._user_service.state = UserState.USERS_GET_USER
            return
        user = user['user']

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
                f'{color}ID: {Style.RESET_ALL}{user.id} | '
                f'{color}Username: {Style.RESET_ALL}'
                f'{user.username} | '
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
            count_cache_users = self._user_service.cache_users(*users)
            print(
                f'{Fore.LIGHTGREEN_EX}Кол-во скопированных пользователей: '
                f'{count_cache_users}'
            )

    def _update_users(
        self,
        string_menu: str,
        download_string: str,
        next_state_error: int,
        word_success: str,
        word_error: str,
        func,
        group_id: int = None,
    ):
        print('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            print(f'  -1. {string_menu}')
        print('  0. Назад')
        users_id = input('> ')
        print(f'{Fore.LIGHTBLACK_EX}{download_string}...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{Fore.RED}Нет скопированных пользователей')
                self._user_service.state = next_state_error
                return
            users = self._user_service.get_cache_users()
        else:
            results = self._user_service.get_users(*map(int, users_id.split()))
            users = []
            is_error = False
            for user in results:
                users.append(user['user'])
                if user['error']:
                    is_error = True
                    print(f'{Fore.RED}Произошла ошибка: {user["error"]}')
            if is_error:
                self._user_service.state = next_state_error
                return
        results = func(users) if group_id is None else func(users, group_id)
        for result in results:
            user = result['user']
            if result['error']:
                print(
                    f'{Fore.RED}  При {word_error} пользователя '
                    f'{user.username}'
                    f' ({user.id}) произошла ошибка: {user["error"]}'
                )
            else:
                print(
                    f'{Fore.LIGHTGREEN_EX}Пользователь {user.username} '
                    f'({user.id}) {word_success}'
                )

    def delete_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Удалить пользователей:'
        )
        self._update_users(
            string_menu='Удалить скопированных пользователей',
            download_string='Удаление пользователей',
            next_state_error=UserState.USERS_DELETE_USER,
            word_success='удален',
            word_error='удалении',
            func=self._user_service.del_users,
        )

    def block_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Блокировать пользователей:'
        )
        self._update_users(
            string_menu='Блокировать скопированных пользователей',
            download_string='Блокировка пользователей',
            next_state_error=UserState.USERS_BLOCK_USER,
            word_success='заблокирован',
            word_error='блокировке',
            func=self._user_service.block_users,
        )

    def unblock_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Пользователи -> '
            f'Разблокировать пользователей:'
        )
        self._update_users(
            string_menu='Разблокировать скопированных пользователей',
            download_string='Активация пользователей',
            next_state_error=UserState.USERS_UNBLOCK_USER,
            word_success='активирован',
            word_error='активации',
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
            case _:
                print(f'{Fore.RED}Непонятная команда')
                self._user_service.state = UserState.GROUPS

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
            print(
                f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}'
                f'{group.id:<{max_length_id}} | '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}'
                f'{group.name:<{max_length_name}} | '
                f'{Fore.LIGHTBLUE_EX}Count members: {Style.RESET_ALL}'
                f'{len(group.members.list(get_all=True))}'
            )
            for subgroup in subgroups:
                print(
                    f'    -> {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}'
                    f'{subgroup.id:<{max_subgroup_length_id}} | '
                    f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}'
                    f'{subgroup.name:<{max_subgroup_length_name}} | '
                    f'{Fore.LIGHTBLUE_EX}Count members: {Style.RESET_ALL}'
                    f'{len(subgroup.members.list(get_all=True))}'
                )

    def create_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Создать группу/подгруппу:'
        )
        print('Введите название группы:')
        print('  0. Назад')
        group_name = input('> ')

        if group_name == '0':
            return

        print('Введите id родительской группы или поставьте прочерк (-):')
        parent_group_id = input('> ')

        if parent_group_id == '-':
            group = self._user_service.create_group(group_name)
            print(
                f'{Fore.LIGHTGREEN_EX}Создана группа: {Style.RESET_ALL}'
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{group.id} | '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{group.name} | '
                f'{Fore.LIGHTBLUE_EX}Path: {Style.RESET_ALL}{group.full_path}'
            )
        else:
            group = self._user_service.create_group(
                group_name, int(parent_group_id)
            )
            print(
                f'{Fore.LIGHTGREEN_EX}Создана подгруппа: {Style.RESET_ALL}'
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{group.id} | '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{group.name} | '
                f'{Fore.LIGHTBLUE_EX}Path: {Style.RESET_ALL}{group.full_path}'
            )

    def delete_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Группы -> '
            f'Удалить группу/подгруппу:'
        )
        print('Введите id группы/подгруппы для удаления:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        try:
            group = self._user_service.get_group(group_id)
        except:
            print(f'{Fore.RED}Группы {group_id} не существует')
            self._user_service.state = UserState.GROUPS_DELETE
            return

        self._user_service.delete_group(group)
        print(f'{Fore.LIGHTGREEN_EX}Группа удалена')

    def show_group_members(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(f'{Style.BRIGHT}Главное меню -> Группы -> Получить участников:')
        print('Введите id группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        try:
            self._user_service.get_group(group_id)
        except:
            print(f'{Fore.RED}Группы {group_id} не существует')
            self._user_service.state = UserState.GROUPS_GET_MEMBERS
            return

        members = self._user_service.get_group_members(group_id)
        for member in members:
            color = Fore.LIGHTBLUE_EX if member.state == 'active' else Fore.RED
            print(
                f'{color}ID: {Style.RESET_ALL}{member.id} | '
                f'{color}Username: {Style.RESET_ALL}'
                f'{member.username} | '
                f'{color}State: {Style.RESET_ALL}{member.state}'
            )
        print()
        print('Скопировать участников? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            users = map(
                lambda u: u['user'],
                self._user_service.get_users(*map(lambda m: m.id, members)),
            )
            count_cache_users = self._user_service.cache_users(*users)
            print(
                f'{Fore.LIGHTGREEN_EX}Кол-во скопированных участников: '
                f'{count_cache_users}'
            )

    def add_members_to_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(f'{Style.BRIGHT}Главное меню -> Группы -> Добавить участников:')
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        try:
            self._user_service.get_group(group_id)
        except:
            print(f'{Fore.RED}Группы {group_id} не существует')
            self._user_service.state = UserState.GROUPS_ADD_MEMBER
            return

        self._update_users(
            string_menu='Добавить скопированных пользователей',
            download_string='Добавление участников',
            next_state_error=UserState.GROUPS_ADD_MEMBER,
            word_success='добавлен',
            word_error='добавлении',
            func=self._user_service.add_members_to_group,
            group_id=group_id,
        )

    def delete_members_from_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(f'{Style.BRIGHT}Главное меню -> Группы -> Удалить участников:')
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))
        print(f'{Fore.LIGHTBLACK_EX}Удаление участников...')

        if group_id == 0:
            return

        try:
            self._user_service.get_group(group_id)
        except:
            print(f'{Fore.RED}Группы {group_id} не существует')
            self._user_service.state = UserState.GROUPS_DELETE_MEMBER
            return

        self._update_users(
            string_menu='Удалить скопированных пользователей из группы',
            download_string='Удаление участников из группы',
            next_state_error=UserState.GROUPS_DELETE_MEMBER,
            word_success='удален',
            word_error='удалении',
            func=self._user_service.del_members_from_group,
            group_id=group_id,
        )

    def show_projects_menu(self):
        print()
        print(f'{Style.BRIGHT}Главное меню -> Проекты:')
        print('  1. Получить список проектов')
        print('  2. Получить структуру проектов')
        print('  3. Получить группы и участников проекта')
        print('  4. Добавить группу в проекты')
        print('  5. Удалить группу из проектов')
        print('  0. Назад')
        choice = int(input('> '))

        match choice:
            case 0:
                self._user_service.state = UserState.MAIN_MENU
            case 1:
                self._user_service.state = UserState.PROJECTS_GET_PROJECTS
            case 2:
                self._user_service.state = UserState.PROJECTS_GET_STRUCTURE
            case 3:
                self._user_service.state = UserState.PROJECTS_GET_MEMBERS
            case 4:
                self._user_service.state = UserState.PROJECTS_ADD_GROUP
            case 5:
                self._user_service.state = UserState.PROJECTS_DELETE_GROUP
            case _:
                print(f'{Fore.RED}Непонятная команда')
                self._user_service.state = UserState.PROJECTS

    def show_projects(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Проекты -> '
            f'Получить список проектов:'
        )
        print(f'{Fore.LIGHTBLACK_EX}Получение списка проектов...')
        projects = self._user_service.get_projects()

        for project in projects:
            print(
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{project.id} | '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{project.name}'
            )

    def show_project_structure(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Проекты -> '
            f'Получить структуру проектов:'
        )
        print(f'{Fore.LIGHTBLACK_EX}Получение структуры проектов...')
        projects_structure = self._user_service.get_projects_structure()
        for project, info in projects_structure.items():
            print(
                f'{Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}{project.id} | '
                f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}{project.name}'
            )
            for key, values in info.items():
                if key == 'members':
                    for member in values:
                        print('  Участники:')
                        color = (
                            Fore.LIGHTBLUE_EX
                            if member.state == 'active'
                            else Fore.RED
                        )
                        print(
                            f'    {color}ID: {Style.RESET_ALL}{member.id} | '
                            f'{color}Username: {Style.RESET_ALL}'
                            f'{member.username} | '
                            f'{color}State: {Style.RESET_ALL}{member.state} | '
                            f'{color}Access level: {Style.RESET_ALL}'
                            f'{member.access_level}'
                        )
                else:
                    print()
                    print('  Группы:', end='')
                    if not values:
                        print(' -')
                        continue
                    print()
                    max_length_group_id = max(
                        map(
                            lambda x: len(str(x['project_group']['group_id'])),
                            values,
                        )
                    )
                    max_length_group_name = max(
                        map(
                            lambda x: len(
                                str(x['project_group']['group_name'])
                            ),
                            values,
                        )
                    )
                    for group_info in values:
                        group = group_info['project_group']
                        print(
                            f'    {Fore.LIGHTGREEN_EX}ID: {Style.RESET_ALL}'
                            f'{group["group_id"]:<{max_length_group_id}} | '
                            f'{Fore.LIGHTGREEN_EX}Name: {Style.RESET_ALL}'
                            f'{group["group_name"]:<{max_length_group_name}}'
                            f' | {Fore.LIGHTGREEN_EX}Access level: '
                            f'{Style.RESET_ALL}'
                            f'{group["group_access_level"]}'
                        )
                        max_length_member_id = max(
                            map(
                                lambda x: len(str(x.id)),
                                group_info['members_group'],
                            )
                        )
                        max_length_member_name = max(
                            map(
                                lambda x: len(str(x.username)),
                                group_info['members_group'],
                            )
                        )
                        for member in group_info['members_group']:
                            color = (
                                Fore.LIGHTBLUE_EX
                                if member.state == 'active'
                                else Fore.RED
                            )
                            print(
                                f'      -> {color}ID: {Style.RESET_ALL}'
                                f'{member.id:<{max_length_member_id}} | '
                                f'{color}Username: {Style.RESET_ALL}'
                                f'{member.username:<{max_length_member_name}}'
                                f' | {color}State: {Style.RESET_ALL}'
                                f'{member.state}'
                            )
                        print()
            print()

    def show_project_members(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Проекты -> '
            f'Получить группы и участников проекта:'
        )
        print('Введите ID проекта:')
        print('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        members = self._user_service.get_project_members(project_id=project_id)
        print('')
        for key, values in members.items():
            if key == 'members':
                print('Участники:')
                for member in values:
                    color = (
                        Fore.LIGHTBLUE_EX
                        if member.state == 'active'
                        else Fore.RED
                    )
                    print(
                        f'  {color}ID: {Style.RESET_ALL}{member.id} | '
                        f'{color}Username: {Style.RESET_ALL}'
                        f'{member.username} | '
                        f'{color}State: {Style.RESET_ALL}{member.state} | '
                        f'{color}Access level: {Style.RESET_ALL}'
                        f'{member.access_level}'
                    )
            else:
                print('Группы:', end='')
                if not values:
                    print(' -')
                    continue
                print()
                for group in values:
                    print(
                        f'  {Fore.LIGHTBLUE_EX}ID: {Style.RESET_ALL}'
                        f'{group["group_id"]} | '
                        f'{Fore.LIGHTBLUE_EX}Name: {Style.RESET_ALL}'
                        f'{group["group_name"]} | '
                        f'{Fore.LIGHTBLUE_EX}Access level: {Style.RESET_ALL}'
                        f'{group["group_access_level"]}'
                    )

    def _update_group_in_projects(
        self, next_state_error, func, word1, word2, word3
    ):
        print('Введите ID группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        try:
            group = self._user_service.get_group(group_id)
        except:
            print(f'{Fore.RED}Группы {group_id} не существует')
            self._user_service.state = next_state_error
            return

        print('Введите ID проектов через пробел:')
        print('  0. Назад')
        project_ids = input('> ')

        if project_ids == '0':
            return

        results = self._user_service.get_projects(
            *map(int, project_ids.split())
        )
        projects = []
        is_error = False
        for result in results:
            projects.append(result['project'])
            if result['error']:
                is_error = True
                print(f'{Fore.RED}Произошла ошибка: {result["error"]}')
        if is_error:
            self._user_service.state = next_state_error
            return

        results = func(group, projects)

        for result in results:
            project = result['project']
            if result['error']:
                print(
                    f"{Fore.RED} При {word1} группы '{group.full_path}' "
                    f"({group.id}) {word2} '{project.name}' ({project.id}) "
                    f'произошла ошибка: {result["error"]}'
                )
            else:
                print(
                    f"{Fore.LIGHTGREEN_EX}Группа '{group.full_path}' "
                    f"({group.id}) {word3} {word2} '{project.name}' "
                    f'({project.id})'
                )

    def add_group_in_projects(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Проекты -> '
            f'Добавить группу в проекты:'
        )
        self._update_group_in_projects(
            next_state_error=UserState.PROJECTS_ADD_GROUP,
            func=self._user_service.add_group_in_projects,
            word1='добавлении',
            word2='в проект',
            word3='добавлена',
        )

    def del_group_from_project(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{Style.BRIGHT}Главное меню -> Проекты -> '
            f'Удалить группу из проектов:'
        )
        self._update_group_in_projects(
            next_state_error=UserState.PROJECTS_DELETE_GROUP,
            func=self._user_service.del_group_from_project,
            word1='удалении',
            word2='из проекта',
            word3='удалена',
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
                        self.show_group_members()
                    case UserState.GROUPS_ADD_MEMBER:
                        self.add_members_to_group()
                    case UserState.GROUPS_DELETE_MEMBER:
                        self.delete_members_from_group()
                    case UserState.PROJECTS:
                        self.show_projects_menu()
                    case UserState.PROJECTS_GET_PROJECTS:
                        self.show_projects()
                    case UserState.PROJECTS_GET_STRUCTURE:
                        self.show_project_structure()
                    case UserState.PROJECTS_GET_MEMBERS:
                        self.show_project_members()
                    case UserState.PROJECTS_ADD_GROUP:
                        self.add_group_in_projects()
                    case UserState.PROJECTS_DELETE_GROUP:
                        self.del_group_from_project()
                    case _:
                        print(f'{Fore.RED}Непонятная команда')
                        self.show_main_menu()
            except GitlabGetError as e:
                print(f'{Fore.RED}Ошибка: {e.error_message}')
            except ValueError as e:
                print(f'{Fore.RED}Неверный формат ввода: {e}')
            except Exception as e:
                print(f'{Fore.RED}Ошибка: {e}')
