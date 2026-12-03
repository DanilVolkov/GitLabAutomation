from colorama import init
from gitlab import GitlabGetError

from core.enums import C, UserState
from core.user_service import UserService


class ConsoleManager:
    """Консольный интерфейс."""

    def __init__(self, user_service: UserService):
        self._user_service = user_service
        init(autoreset=True)

    def show_main_menu(self):
        print(f'\n{C.BOLD}Главное меню:{C.RESET}')
        print('  1. Пользователи')
        print('  2. Группы')
        print('  3. Проекты')
        print('  4. Сформировать отчет')
        print('  5. Выйти')
        choice = int(input('> '))

        match choice:
            case 1:
                self._user_service.state = UserState.USERS
            case 2:
                self._user_service.state = UserState.GROUPS
            case 3:
                self._user_service.state = UserState.PROJECTS
            case 4:
                self._user_service.state = UserState.ORDER
            case 5:
                print(
                    '\n\n=================='
                    '\n До новых встреч!'
                    '\n=================='
                )
                exit()
            case _:
                print(f'{C.RED}Непонятная команда{C.RESET}')
                self._user_service.state = UserState.MAIN_MENU

    def show_users_menu(self):
        print(f'\n{C.BOLD}Главное меню -> Пользователи:{C.RESET}')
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
                print(f'{C.RED}Непонятная команда{C.RESET}')
                self._user_service.state = UserState.USERS

    def show_user(self):
        self._user_service.state = UserState.USERS
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Получить пользователя:{C.RESET}'
        )
        print('Введите ID пользователя:')
        print('  0. Назад')
        user_id = int(input('> '))

        if user_id == 0:
            return

        user = self._user_service.get_user_info(user_id)
        if user.error_msg:
            print(
                f'{C.RED}При получении пользователя произошла ошибка: '
                f'{user.error_msg}{C.RESET}'
            )
            self._user_service.state = UserState.USERS_GET_USER
            return

        print(f'\n{C.BOLD}Информация:{C.RESET}')
        print(f'  {C.BLUE}ID: {C.RESET}{user.id}')
        print(f'  {C.BLUE}Username: {C.RESET}{user.username}')
        print(f'  {C.BLUE}State: {C.RESET}{user.state}')
        print(
            f'  {C.BLUE}Created at: {C.RESET}'
            f'{user.created_at.strftime("%d.%m.%Y %H:%M:%S")}'
        )
        print(
            f'  {C.BLUE}Last activity on: {C.RESET}'
            f'{
                user.last_activity.strftime("%d.%m.%Y")
                if user.last_activity
                else "-"
            }'
        )
        print(f'  {C.BLUE}Highest role: {C.RESET}{user.highest_role}')
        print(f'  {C.BLUE}Sign in count: {C.RESET}{user.sign_in_count}')

        if not user.projects:
            print(f'  {C.BLUE}User projects:{C.RESET} -')
        else:
            max_length_id = max(map(lambda p: len(str(p.id)), user.projects))
            max_length_name = max(
                map(lambda p: len(p.name_with_namespace), user.projects)
            )
            print(f'  {C.BLUE}User projects:{C.RESET}')
            for p in user.projects:
                msg = (
                    f'    {C.BLUE}ID: {C.RESET}'
                    f'{p.id:<{max_length_id}}{C.YELLOW} | {C.RESET}'
                    f'{C.BLUE}Name: {C.RESET}'
                    f'{p.name_with_namespace:<{max_length_name}}'
                )
                if p.forked_from_project:
                    msg += (
                        f'{C.YELLOW} | {C.RESET}'
                        f'{C.BLUE}Forked from project: {C.RESET}'
                        f'{p.forked_from_project.name_with_namespace} '
                        f'(ID={p.forked_from_project.id})'
                    )
                print(msg)

        if not user.groups:
            print(f'  {C.BLUE}User groups:{C.RESET} -')
        else:
            max_length_id = max(map(lambda g: len(str(g.id)), user.groups))
            max_length_name = max(map(lambda g: len(g.full_path), user.groups))
            print(f'  {C.BLUE}User groups:{C.RESET}')
            for g in user.groups:
                print(
                    f'    {C.BLUE}ID: {C.RESET}'
                    f'{g.id:<{max_length_id}}{C.YELLOW} | {C.RESET}'
                    f'{C.BLUE}Full path: {C.RESET}'
                    f'{g.full_path:<{max_length_name}}'
                )

    def show_users(self):
        self._user_service.state = UserState.USERS
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Получить пользователей:{C.RESET}'
        )
        users = self._user_service.get_users()

        for user in users:
            color = C.BLUE if user.state == 'active' else C.RED
            print(
                f'{color}ID: {C.RESET}{user.id} | '
                f'{color}Username: {C.RESET}'
                f'{user.username} | '
                f'{color}State: {C.RESET}{user.state}'
            )

    def create_users(self):
        self._user_service.state = UserState.USERS
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Создать пользователя:{C.RESET}'
        )
        print('Введите кол-во пользователей:')
        count_users = int(input('> '))
        print(f'{C.BOLD}Создание пользователей...{C.RESET}')
        users = self._user_service.create_users(count_users)
        print(
            f'{C.BOLD}{C.GREEN}Созданы пользователи '
            f'({len(users)}):{C.RESET}{C.RESET}'
        )
        for user in users:
            print(
                f'  {C.BLUE}ID: {C.RESET}{user.id};'
                f'  {C.BLUE}Username: {C.RESET}'
                f'{user.username}.'
            )
        print('\nСкопировать пользователей? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*users)
            print(
                f'{C.GREEN}Кол-во скопированных пользователей: '
                f'{count_cache_users}{C.RESET}'
            )

    def _update_users(
        self,
        string_menu: str,
        download_string: str,
        next_state_error: int,
        word_success: str,
        word_error: str,
        func,
        group_id: int | None = None,
    ):
        print('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            print(f'  -1. {string_menu}')
        print('  0. Назад')
        users_id = input('> ')
        print(f'{download_string}...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{C.RED}Нет скопированных пользователей')
                self._user_service.state = next_state_error
                return
            user_ids = list(
                map(lambda u: u.id, self._user_service.get_cache_users())
            )
        else:
            user_ids = list(map(int, users_id.split()))

        users = (
            func(user_ids) if group_id is None else func(group_id, user_ids)
        )
        for user in users:
            if user.error_msg:
                print(
                    f'{C.RED}При {word_error} пользователя с '
                    f'ID={user.id} произошла ошибка: {user.error_msg}'
                    f'{C.RESET}'
                )
            else:
                print(
                    f'{C.GREEN}Пользователь с ID={user.id} '
                    f'{word_success}{C.RESET}'
                )

    def delete_users(self):
        self._user_service.state = UserState.USERS
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Удалить пользователей:{C.RESET}'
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
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Блокировать пользователей:{C.RESET}'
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
        print(
            f'\n{C.BOLD}Главное меню -> Пользователи -> '
            f'Разблокировать пользователей:{C.RESET}'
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
        print(f'\n{C.BOLD}Главное меню -> Группы:{C.RESET}')
        print('  1. Получить структуру групп')
        print('  2. Создать группу/подгруппу')
        print('  3. Удалить группу/подгруппу')
        print('  4. Получить участников группы')
        print('  5. Добавить участников в группу')
        print('  6. Удалить участников из группы')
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
                print(f'{C.RED}Непонятная команда{C.RESET}')
                self._user_service.state = UserState.GROUPS

    def show_group_structure(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Получить структуру групп:{C.RESET}'
        )
        print('Получение структуры групп...')
        groups = self._user_service.get_group_structure()

        max_length_id = max(map(lambda g: len(str(g.id)), groups))
        max_length_name = max(map(lambda g: len(g.name), groups))

        subgroups_info = [
            (len(str(subgroup.id)), len(subgroup.name))
            for group in groups
            for subgroup in group.subgroups
        ]
        max_subgroup_length_id = max(
            subgroups_info, key=lambda x: x[0], default=(0, 0)
        )[0]
        max_subgroup_length_name = max(
            subgroups_info, key=lambda x: x[1], default=(0, 0)
        )[1]
        print(f'\n{C.BOLD}Структура групп:{C.RESET}')
        for group in groups:
            print(
                f'{C.BLUE}ID: {C.RESET}'
                f'{group.id:<{max_length_id}} | '
                f'{C.BLUE}Name: {C.RESET}'
                f'{group.name:<{max_length_name}} | '
                f'{C.BLUE}Count members: {C.RESET}'
                f'{group.count_members}'
            )
            for subgroup in group.subgroups:
                print(
                    f'    -> {C.BLUE}ID: {C.RESET}'
                    f'{subgroup.id:<{max_subgroup_length_id}} | '
                    f'{C.BLUE}Name: {C.RESET}'
                    f'{subgroup.name:<{max_subgroup_length_name}} | '
                    f'{C.BLUE}Count members: {C.RESET}'
                    f'{subgroup.count_members}'
                )
            if group.subgroups:
                print()

    def create_group(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Создать группу/подгруппу:{C.RESET}'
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
                f'{C.GREEN}Создана группа: {C.RESET}'
                f'{C.BLUE}ID: {C.RESET}{group.id} | '
                f'{C.BLUE}Name: {C.RESET}{group.name} | '
                f'{C.BLUE}Path: {C.RESET}{group.full_path}'
            )
        else:
            group = self._user_service.create_group(
                group_name, int(parent_group_id)
            )
            print(
                f'{C.GREEN}Создана подгруппа: {C.RESET}'
                f'{C.BLUE}ID: {C.RESET}{group.id} | '
                f'{C.BLUE}Name: {C.RESET}{group.name} | '
                f'{C.BLUE}Path: {C.RESET}{group.full_path}'
            )

    def delete_group(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Удалить группу/подгруппу:{C.RESET}'
        )
        print('Введите id группы/подгруппы для удаления:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.delete_group(group_id)
        if group.error_msg:
            print(
                f'{C.RED}При удалении группы с ID={group_id} произошла '
                f'ошибка: {group.error_msg}{C.RESET}'
            )
            self._user_service.state = UserState.GROUPS_DELETE
        else:
            print(f'{C.GREEN}Группа удалена{C.RESET}')

    def show_group_members(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Получить участников группы:{C.RESET}'
        )
        print('Введите id группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id, get_members=True)
        if group.error_msg:
            print(
                f'{C.RED}При получении группы {group_id} произошла '
                f'ошибка: {group.error_msg}{C.RESET}'
            )
            self._user_service.state = UserState.GROUPS_GET_MEMBERS
            return

        for member in group.members:
            color = C.BLUE if member.state == 'active' else C.RED
            print(
                f'{color}ID: {C.RESET}{member.id} | '
                f'{color}Username: {C.RESET}'
                f'{member.username} | '
                f'{color}State: {C.RESET}{member.state}'
            )
        print('\nСкопировать участников? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*group.members)
            print(
                f'{C.GREEN}Кол-во скопированных участников: '
                f'{count_cache_users}{C.RESET}'
            )

    def add_members_to_group(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Добавить участников в группу:{C.RESET}'
        )
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        # group = self._user_service.get_group(group_id)
        # if group.error_msg:
        #     print(
        #         f'{C.RED}При получении группы {group_id} произошла '
        #         f'ошибка: {group.error_msg}{C.RESET}'
        #     )
        #     self._user_service.state = UserState.GROUPS_ADD_MEMBER
        #     return

        self._update_users(
            string_menu='Добавить скопированных пользователей',
            download_string='Добавление участников',
            next_state_error=UserState.GROUPS_ADD_MEMBER,
            word_success='добавлен в группу',
            word_error='добавлении',
            func=self._user_service.add_members_to_group,
            group_id=group_id,
        )

    def delete_members_from_group(self):
        self._user_service.state = UserState.GROUPS
        print(
            f'\n{C.BOLD}Главное меню -> Группы -> '
            f'Удалить участников из группы:{C.RESET}'
        )
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))
        print('Удаление участников...')

        if group_id == 0:
            return

        self._update_users(
            string_menu='Удалить скопированных пользователей из группы',
            download_string='Удаление участников из группы',
            next_state_error=UserState.GROUPS_DELETE_MEMBER,
            word_success='удален из группы',
            word_error='удалении',
            func=self._user_service.del_members_from_group,
            group_id=group_id,
        )

    def show_projects_menu(self):
        print(f'\n{C.BOLD}Главное меню -> Проекты:{C.RESET}')
        print('  1. Получить список проектов')
        print('  2. Получить структуру проектов')
        print('  3. Получить группы и участников проекта')
        print('  4. Добавить группу в проекты')
        print('  5. Удалить группу из проектов')
        print('  6. Форкнуть проект')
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
            case 6:
                self._user_service.state = UserState.PROJECTS_FORK
            case _:
                print(f'{C.RED}Непонятная команда{C.RESET}')
                self._user_service.state = UserState.PROJECTS

    def show_projects(self):
        self._user_service.state = UserState.PROJECTS
        print(
            f'\n{C.BOLD}Главное меню -> Проекты -> '
            f'Получить список проектов:{C.RESET}'
        )
        print('Получение списка проектов...')
        projects = self._user_service.get_projects()

        for project in projects:
            print(
                f'{C.BLUE}ID: {C.RESET}{project.id} | '
                f'{C.BLUE}Name: {C.RESET}'
                f'{project.name_with_namespace}'
            )

    def show_project_structure(self):
        self._user_service.state = UserState.PROJECTS
        print(
            f'\n{C.BOLD}Главное меню -> Проекты -> '
            f'Получить структуру проектов:{C.RESET}'
        )
        print('Получение структуры проектов...')
        projects_structure = self._user_service.get_projects_structure()

        print(f'\n{C.BOLD}Структура проектов:{C.RESET}')
        for ps in projects_structure:
            print(
                f'{C.BLUE}ID: {C.RESET}{ps.id} | '
                f'{C.BLUE}Name: {C.RESET}'
                f'{ps.name_with_namespace}'
            )

            if not ps.members:
                print(f'{C.YELLOW}  Участники:{C.RESET} -')
            else:
                print(f'{C.YELLOW}  Участники:{C.RESET}')
            for member in ps.members:
                color = C.BLUE if member.state == 'active' else C.RED
                print(
                    f'    {color}ID: {C.RESET}{member.id}'
                    f'{C.YELLOW} | {C.RESET}'
                    f'{color}Username: {C.RESET}{member.username}'
                    f'{C.YELLOW} | {C.RESET}'
                    f'{color}State: {C.RESET}{member.state}'
                    f'{C.YELLOW} | {C.RESET}'
                    f'{color}Access level: {C.RESET}{member.access_level}'
                )

            if not ps.groups:
                print(f'{C.YELLOW}  Группы:{C.RESET} -\n')
                continue
            print(f'{C.YELLOW}  Группы:{C.RESET}')
            max_length_id = max(map(lambda g: len(str(g.id)), ps.groups))
            max_length_name = max(map(lambda g: len(g.name), ps.groups))

            for g in ps.groups:
                print(
                    f'    {C.GREEN}ID: {C.RESET}'
                    f'{g.id:<{max_length_id}}'
                    f'{C.YELLOW} | {C.RESET}'
                    f'{C.GREEN}Name: {C.RESET}'
                    f'{g.name:<{max_length_name}}'
                    f'{C.YELLOW} | {C.RESET}'
                    f'{C.GREEN}Access level: {C.RESET}'
                    f'{g.group_access_level}'
                )
            print()

    def show_project_members(self):
        self._user_service.state = UserState.PROJECTS
        print(
            f'\n{C.BOLD}Главное меню -> Проекты -> '
            f'Получить группы и участников проекта:{C.RESET}'
        )
        print('Введите ID проекта:')
        print('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        members = self._user_service.get_project_members(project_id)
        for key, values in members.items():
            if key == 'members':
                print('Участники:')
                for member in values:
                    color = C.BLUE if member.state == 'active' else C.RED
                    print(
                        f'  {color}ID: {C.RESET}{member.id}'
                        f'{C.YELLOW} | {C.RESET}'
                        f'{color}Username: {C.RESET}{member.username}'
                        f'{C.YELLOW} | {C.RESET}'
                        f'{color}State: {C.RESET}{member.state}'
                        f'{C.YELLOW} | {C.RESET}'
                        f'{color}Access level: {C.RESET}'
                        f'{member.access_level}'
                    )
            else:
                if not values:
                    print('Группы: -')
                    continue
                print('Группы:')
                for group in values:
                    print(
                        f'  {C.BLUE}ID: {C.RESET}{group.id}'
                        f'{C.YELLOW} | {C.RESET}'
                        f'{C.BLUE}Name: {C.RESET}{group.name}'
                        f'{C.YELLOW} | {C.RESET}'
                        f'{C.BLUE}Access level: {C.RESET}'
                        f'{group.group_access_level}'
                    )

    def _update_group_in_projects(
        self,
        next_state_error: int,
        func,
        word1: str,
        word2: str,
        word3: str,
        access_level: int | None = None,
    ):
        print('Введите ID группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id)
        if group.error_msg:
            print(
                f'{C.RED}При получении группы {group_id} '
                f'произошла ошибка: {group.error_msg}{C.RESET}'
            )
            self._user_service.state = next_state_error
            return

        print('Введите ID проектов через пробел:')
        cache_projects = self._user_service.get_cache_projects()
        if cache_projects:
            print(' -1. Вставить скопированные проекты')
        print('  0. Назад')
        project_ids = input('> ')

        if project_ids == '0':
            return

        if project_ids == '-1':
            if cache_projects is None:
                print(f'{C.RED}Нет скопированных проектов{C.RESET}')
                self._user_service.state = next_state_error
                return
            project_ids = list(map(lambda p: p.id, cache_projects))
        else:
            project_ids = list(map(int, project_ids.split()))

        if access_level is None:
            projects = func(group.id, project_ids)
        else:
            projects = func(group.id, project_ids, access_level)

        for project in projects:
            if project.error_msg:
                print(
                    f"{C.RED}При {word1} группы '{group.full_path}' "
                    f'({group.id}) {word2} с ID={project.id} произошла ошибка:'
                    f' {project.error_msg}{C.RESET}'
                )
            else:
                print(
                    f"{C.GREEN}Группа '{group.full_path}' "
                    f'c ID={group.id} {word3} {word2} c ID={project.id}'
                    f'{C.RESET}'
                )

    def add_group_in_projects(self):
        self._user_service.state = UserState.PROJECTS
        print(
            f'{C.BOLD}Главное меню -> Проекты -> '
            f'Добавить группу в проекты:{C.RESET}'
        )
        print('Введите уровень доступа группы:')
        print('  1. Reporter')
        print('  2. Maintainer')
        print('  0. Назад')
        access_level = int(input('> '))

        if access_level == 0:
            return

        self._update_group_in_projects(
            next_state_error=UserState.PROJECTS_ADD_GROUP,
            func=self._user_service.add_group_in_projects,
            word1='добавлении',
            word2='в проект',
            word3='добавлена',
            access_level=access_level,
        )

    def del_group_from_project(self):
        self._user_service.state = UserState.PROJECTS
        print(
            f'{C.BOLD}Главное меню -> Проекты -> '
            f'Удалить группу из проектов:{C.RESET}'
        )
        self._update_group_in_projects(
            next_state_error=UserState.PROJECTS_DELETE_GROUP,
            func=self._user_service.del_group_from_project,
            word1='удалении',
            word2='из проекта',
            word3='удалена',
        )

    def fork_project_to_users(self):
        self._user_service.state = UserState.PROJECTS
        print(f'{C.BOLD}Главное меню -> Проекты -> Форкнуть проект:{C.RESET}')
        print('Введите ID проекта:')
        print('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        project = self._user_service.get_project_info(project_id)
        if project.error_msg:
            print(
                f'{C.RED}При получении проекта {project_id} '
                f'произошла ошибка: {project.error_msg}{C.RESET}'
            )
            self._user_service.state = UserState.PROJECTS_FORK
            return

        print('Введите название дополнительной ветки в новых проектах:')
        print('  0. Назад')
        branch_name = input('> ')

        print('Введите ID пользователей через пробел:')
        cache_users = self._user_service.get_cache_users()
        if cache_users:
            print('  -1. Вставить скопированных пользователей')
        print('  0. Назад')
        user_ids = input('> ')

        if user_ids == '0':
            return

        if user_ids == '-1':
            if cache_users is None:
                print(f'{C.RED}Нет скопированных пользователей{C.RESET}')
                self._user_service.state = UserState.PROJECTS_FORK
                return
            user_ids = list(
                map(lambda u: u.id, self._user_service.get_cache_users())
            )
        else:
            user_ids = list(map(int, user_ids.split()))

        projects = self._user_service.fork_project_to_users(
            project_id, user_ids, branch_name
        )

        for project, user_id in projects:
            if project.error_msg:
                print(
                    f'{C.RED}При форке проекта с ID={project_id} для '
                    f'пользователя с ID={user_id} произошла ошибка: '
                    f'{project.error_msg}{C.RESET}'
                )
            else:
                print(
                    f'{C.GREEN}Сделан форк проекта с ID={project.id} '
                    f'для пользователя с ID={user_id}. ID нового проекта: '
                    f'{project.id}{C.RESET}'
                )
        print('\nСкопировать новые проекты? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_projects = self._user_service.cache_projects(
                *map(lambda x: x[0], projects)
            )
            print(
                f'{C.GREEN}Кол-во скопированных проектов: '
                f'{count_cache_projects}{C.RESET}'
            )

    def generate_excel_order(self):
        self._user_service.state = UserState.MAIN_MENU
        print(f'{C.BOLD}Главное меню -> Сформировать отчет:{C.RESET}')
        print('Выберите курс:')
        print('  1. Базовый Python')
        print('  0. Назад')
        course = int(input('> '))

        if course == 0:
            return

        print('Введите ID группы студентов:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        self._user_service.set_course_order(course)

        print('Получение данных из GitLab...')
        self._user_service.get_data_from_gitlab(group_id)
        print(f'{C.GREEN}Данные из GitLab получены{C.RESET}')
        print()
        print(f'{C.BOLD}Создание отчета{C.RESET}')
        self._user_service.create_excel_order()
        print(f'{C.BOLD}{C.GREEN}Отчет создан{C.RESET}')

    def run(self):
        while True:
            try:
                match self._user_service.state:
                    case UserState.MAIN_MENU:
                        self.show_main_menu()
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
                    case UserState.PROJECTS_FORK:
                        self.fork_project_to_users()
                    case UserState.ORDER:
                        self.generate_excel_order()
                    case _:
                        print(f'{C.RED}Непонятная команда{C.RESET}')
                        self.show_main_menu()
            except GitlabGetError as e:
                print(f'{C.RED}Ошибка: {e.error_message}{C.RESET}')
            except ValueError as e:
                print(f'{C.RED}Неверный формат ввода: {e}{C.RESET}')
            except KeyboardInterrupt:
                print(
                    '\n\n=================='
                    '\n До новых встреч!'
                    '\n=================='
                )
                exit()
            except Exception as e:
                print(f'{C.RED}Ошибка: {e}{C.RESET}')
