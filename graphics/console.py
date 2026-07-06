from colorama import init
from gitlab import GitlabGetError

from core.models import ColorModel
from core.user_service import UserService, UserState


class ConsoleManager:
    """Консольный интерфейс."""

    def __init__(self, user_service: UserService):
        self._user_service = user_service
        self._c = ColorModel()
        init(autoreset=True)

    def show_main_menu(self):
        print()
        print(f'{self._c.bright}Главное меню:')
        print('  1. Пользователи')
        print('  2. Группы')
        print('  3. Проекты')
        print('  4. Выйти')
        print()
        choice = int(input('> '))

        match choice:
            case 1:
                self._user_service.state = UserState.USERS
            case 2:
                self._user_service.state = UserState.GROUPS
            case 3:
                self._user_service.state = UserState.PROJECTS
            case 4:
                print('До новых встреч!')
                exit()
            case _:
                print(f'{self._c.red}Непонятная команда')
                self._user_service.state = UserState.MAIN_MENU

    # def show_connection_menu(self):
    #     print()
    #     print(f'{self._c.bright}Главное меню -> Подключение к gitlab:')
    #     print('Выбери способ подключения:')
    #     print('  1. По токену')
    #     print('  0. Назад')
    #     choice = int(input('> '))
    #
    #     match choice:
    #         case 0:
    #             self._user_service.state = UserState.MAIN_MENU
    #         case 1:
    #             self._user_service.connect_to_gitlab()
    #             print(f'{self._c.bright}{self._c.green}Подключен')
    #             self._user_service.state = UserState.MAIN_MENU

    def show_users_menu(self):
        print()
        print(f'{self._c.bright}Главное меню -> Пользователи:')
        print('  1. Получить пользователя')
        print('  2. Получить список пользователей')
        print('  3. Создать пользователей')
        print('  4. Создать сертификаты для пользователей')
        print('  5. Удалить пользователей')
        print('  6. Блокировать пользователей')
        print('  7. Разблокировать пользователей')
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
                self._user_service.state = UserState.USERS_CERTS
            case 5:
                self._user_service.state = UserState.USERS_DELETE_USER
            case 6:
                self._user_service.state = UserState.USERS_BLOCK_USER
            case 7:
                self._user_service.state = UserState.USERS_UNBLOCK_USER
            case _:
                print(f'{self._c.red}Непонятная команда')
                self._user_service.state = UserState.USERS

    def show_user(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{self._c.bright}Главное меню -> Пользователи -> '
            f'Получить пользователя:'
        )
        print('Введите ID пользователя:')
        print('  0. Назад')
        user_id = int(input('> '))

        if user_id == 0:
            return

        user = self._user_service.get_users(user_id)[0]
        if user.error_msg:
            print(
                f'{self._c.red}При получении пользователя произошла ошибка: '
                f'{user.error_msg}'
            )
            self._user_service.state = UserState.USERS_GET_USER
            return

        print()
        print(f'{self._c.bright}Информация:')
        print(f'  {self._c.blue}ID: {self._c.reset}{user.id}')
        print(f'  {self._c.blue}Username: {self._c.reset}{user.username}')
        print(f'  {self._c.blue}State: {self._c.reset}{user.state}')
        print(
            f'  {self._c.blue}Created at: {self._c.reset}'
            f'{user.created_at.strftime("%d.%m.%Y %H:%M:%S")}'
        )
        print(
            f'  {self._c.blue}Last activity on: {self._c.reset}'
            f'{
                user.last_activity.strftime("%d.%m.%Y")
                if user.last_activity
                else "-"
            }'
        )
        print(
            f'  {self._c.blue}Highest role: {self._c.reset}{user.highest_role}'
        )
        print(
            f'  {self._c.blue}Sign in count: {self._c.reset}'
            f'{user.sign_in_count}'
        )
        projects = self._user_service.get_user_projects(user.id)
        print(f'  {self._c.blue}User projects:', end='')
        if not projects:
            print(' -')
        else:
            max_length_id = max(map(lambda p: len(str(p.id)), projects))
            max_length_name = max(
                map(lambda p: len(p.name_with_namespace), projects)
            )
            print()
            for p in projects:
                print(
                    f'    {self._c.blue}ID: {self._c.reset}'
                    f'{p.id:<{max_length_id}}{self._c.yellow} | {self._c.blue}'
                    f'Name: {self._c.reset}'
                    f'{p.name_with_namespace:<{max_length_name}}',
                    end='',
                )
                if p.forked_from_project:
                    print(
                        f'{self._c.yellow} | {self._c.blue}Forked from '
                        f'project: {self._c.reset}'
                        f'{p.forked_from_project.name_with_namespace} '
                        f'(ID={p.forked_from_project.id})'
                    )
                else:
                    print()
        groups = self._user_service.get_user_groups(user.id)
        print(f'  {self._c.blue}User groups:', end='')
        if not groups:
            print(' -')
        else:
            max_length_id = max(map(lambda g: len(str(g.id)), groups))
            max_length_name = max(map(lambda g: len(g.full_path), groups))
            print()
            for g in groups:
                print(
                    f'    {self._c.blue}ID: {self._c.reset}'
                    f'{g.id:<{max_length_id}}{self._c.yellow} | {self._c.blue}'
                    f'Full path: {self._c.reset}'
                    f'{g.full_path:<{max_length_name}}'
                )

    def show_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{self._c.bright}Главное меню -> Пользователи -> '
            f'Получить пользователей:'
        )
        users = self._user_service.get_users()

        for user in users:
            color = self._c.blue if user.state == 'active' else self._c.red
            print(
                f'{color}ID: {self._c.reset}{user.id} | '
                f'{color}Username: {self._c.reset}'
                f'{user.username} | '
                f'{color}State: {self._c.reset}{user.state}'
            )

    def create_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{self._c.bright}Главное меню -> Пользователи -> '
            f'Создать пользователя:'
        )
        print('Введите кол-во пользователей:')
        count_users = int(input('> '))
        print(f'{self._c.grey}Создание пользователей...')
        users = self._user_service.create_users(count_users)
        print(
            f'{self._c.bright}{self._c.green}Созданы пользователи '
            f'({len(users)}):'
        )
        for user in users:
            print(
                f'  {self._c.blue}ID: {self._c.reset}{user.id};'
                f'  {self._c.blue}Username: {self._c.reset}'
                f'{user.username}.'
            )
        print()
        print('Скопировать пользователей? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*users)
            print(
                f'{self._c.green}Кол-во скопированных пользователей: '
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
        group_id: int | None = None,
    ):
        print('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            print(f'  -1. {string_menu}')
        print('  0. Назад')
        users_id = input('> ')
        print(f'{self._c.grey}{download_string}...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{self._c.red}Нет скопированных пользователей')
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
                    f'{self._c.red}При {word_error} пользователя с '
                    f'ID={user.id} произошла ошибка: {user.error_msg}'
                )
            else:
                print(
                    f'{self._c.green}Пользователь с ID={user.id} '
                    f'{word_success}'
                )

    def delete_users(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{self._c.bright}Главное меню -> Пользователи -> '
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
            f'{self._c.bright}Главное меню -> Пользователи -> '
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
            f'{self._c.bright}Главное меню -> Пользователи -> '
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

    def create_user_certs(self):
        self._user_service.state = UserState.USERS
        print()
        print(
            f'{self._c.bright}Главное меню -> Пользователи -> '
            f'Создать сертификаты:'
        )
        print('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            print('  -1. Вставить скопированных пользователей')
        print('  0. Назад')
        users_id = input('> ')
        print(f'{self._c.grey}Создание сертификатов...')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                print(f'{self._c.red}Нет скопированных пользователей')
                self._user_service.state = UserState.USERS_CERTS
                return
            user_ids = list(
                map(lambda u: u.id, self._user_service.get_cache_users())
            )
        else:
            user_ids = list(map(int, users_id.split()))

        

    def show_groups_menu(self):
        print()
        print(f'{self._c.bright}Главное меню -> Группы:')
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
                print(f'{self._c.red}Непонятная команда')
                self._user_service.state = UserState.GROUPS

    def show_group_structure(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
            f'Получить структуру групп:'
        )
        print(f'{self._c.grey}Получение структуры групп...')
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
        for group in groups:
            print(
                f'{self._c.blue}ID: {self._c.reset}'
                f'{group.id:<{max_length_id}} | '
                f'{self._c.blue}Name: {self._c.reset}'
                f'{group.name:<{max_length_name}} | '
                f'{self._c.blue}Count members: {self._c.reset}'
                f'{group.count_members}'
            )
            for subgroup in group.subgroups:
                print(
                    f'    -> {self._c.blue}ID: {self._c.reset}'
                    f'{subgroup.id:<{max_subgroup_length_id}} | '
                    f'{self._c.blue}Name: {self._c.reset}'
                    f'{subgroup.name:<{max_subgroup_length_name}} | '
                    f'{self._c.blue}Count members: {self._c.reset}'
                    f'{subgroup.count_members}'
                )
            if group.subgroups:
                print()

    def create_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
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
                f'{self._c.green}Создана группа: {self._c.reset}'
                f'{self._c.blue}ID: {self._c.reset}{group.id} | '
                f'{self._c.blue}Name: {self._c.reset}{group.name} | '
                f'{self._c.blue}Path: {self._c.reset}{group.full_path}'
            )
        else:
            group = self._user_service.create_group(
                group_name, int(parent_group_id)
            )
            print(
                f'{self._c.green}Создана подгруппа: {self._c.reset}'
                f'{self._c.blue}ID: {self._c.reset}{group.id} | '
                f'{self._c.blue}Name: {self._c.reset}{group.name} | '
                f'{self._c.blue}Path: {self._c.reset}{group.full_path}'
            )

    def delete_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
            f'Удалить группу/подгруппу:'
        )
        print('Введите id группы/подгруппы для удаления:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.delete_group(group_id)
        if group.error_msg:
            print(
                f'{self._c.red}При удалении группы с ID={group_id} произошла '
                f'ошибка: {group.error_msg}'
            )
            self._user_service.state = UserState.GROUPS_DELETE
        else:
            print(f'{self._c.green}Группа удалена')

    def show_group_members(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
            f'Получить участников группы:'
        )
        print('Введите id группы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id)
        if group.error_msg:
            print(
                f'{self._c.red}При получении группы {group_id} произошла '
                f'ошибка: {group.error_msg}'
            )
            self._user_service.state = UserState.GROUPS_GET_MEMBERS
            return

        members = self._user_service.get_group_members(group_id)
        for member in members:
            color = self._c.blue if member.state == 'active' else self._c.red
            print(
                f'{color}ID: {self._c.reset}{member.id} | '
                f'{color}Username: {self._c.reset}'
                f'{member.username} | '
                f'{color}State: {self._c.reset}{member.state}'
            )
        print()
        print('Скопировать участников? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*members)
            print(
                f'{self._c.green}Кол-во скопированных участников: '
                f'{count_cache_users}'
            )

    def add_members_to_group(self):
        self._user_service.state = UserState.GROUPS
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
            f'Добавить участников в группу:'
        )
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id)
        if group.error_msg:
            print(
                f'{self._c.red}При добавлении группы {group_id} произошла '
                f'ошибка: {group.error_msg}'
            )
            self._user_service.state = UserState.GROUPS_ADD_MEMBER
            return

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
        print()
        print(
            f'{self._c.bright}Главное меню -> Группы -> '
            f'Удалить участников из группы:'
        )
        print('Введите id группы/подгруппы:')
        print('  0. Назад')
        group_id = int(input('> '))
        print(f'{self._c.grey}Удаление участников...')

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id)
        if group.error_msg:
            print(
                f'{self._c.red}При удалении группы {group_id} '
                f'произошла ошибка: {group.error_msg}'
            )
            self._user_service.state = UserState.GROUPS_DELETE_MEMBER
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
        print()
        print(f'{self._c.bright}Главное меню -> Проекты:')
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
                print(f'{self._c.red}Непонятная команда')
                self._user_service.state = UserState.PROJECTS

    def show_projects(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{self._c.bright}Главное меню -> Проекты -> '
            f'Получить список проектов:'
        )
        print(f'{self._c.grey}Получение списка проектов...')
        projects = self._user_service.get_projects()

        for project in projects:
            print(
                f'{self._c.blue}ID: {self._c.reset}{project.id} | '
                f'{self._c.blue}Name: {self._c.reset}'
                f'{project.name_with_namespace}'
            )

    def show_project_structure(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{self._c.bright}Главное меню -> Проекты -> '
            f'Получить структуру проектов:'
        )
        print(f'{self._c.grey}Получение структуры проектов...')
        projects_structure = self._user_service.get_projects_structure()
        for ps in projects_structure:
            print(
                f'{self._c.blue}ID: {self._c.reset}{ps.project.id} | '
                f'{self._c.blue}Name: {self._c.reset}'
                f'{ps.project.name_with_namespace}'
            )
            for member in ps.members:
                print(f'{self._c.yellow}  Участники:')
                color = (
                    self._c.blue if member.state == 'active' else self._c.red
                )
                print(
                    f'    {color}ID: {self._c.reset}{member.id}'
                    f'{self._c.yellow} | {color}Username: {self._c.reset}'
                    f'{member.username}{self._c.yellow} | '
                    f'{color}State: {self._c.reset}{member.state}'
                    f'{self._c.yellow} | {color}Access level: {self._c.reset}'
                    f'{member.access_level}'
                )

            print(f'{self._c.yellow}  Группы:', end='')
            if not ps.groups:
                print(' -')
                continue
            print()
            max_length_id = max(
                map(lambda g: len(str(g['project_group'].id)), ps.groups)
            )
            max_length_name = max(
                map(lambda g: len(g['project_group'].name), ps.groups)
            )

            for group in ps.groups:
                g = group['project_group']
                print(
                    f'    {self._c.green}ID: {self._c.reset}'
                    f'{g.id:<{max_length_id}}{self._c.yellow} | '
                    f'{self._c.green}Name: {self._c.reset}'
                    f'{g.name:<{max_length_name}}'
                    f'{self._c.yellow} | {self._c.green}Access level: '
                    f'{self._c.reset}'
                    f'{g.group_access_level}'
                )
                members_group = group['members_group']
                max_length_member_id = max(
                    map(
                        lambda x: len(str(x.id)),
                        members_group,
                    )
                )
                max_length_member_name = max(
                    map(
                        lambda x: len(str(x.username)),
                        members_group,
                    )
                )
                for member in members_group:
                    color = (
                        self._c.blue
                        if member.state == 'active'
                        else self._c.red
                    )
                    print(
                        f'      -> {color}ID: {self._c.reset}'
                        f'{member.id:<{max_length_member_id}}'
                        f'{self._c.yellow} | {color}Username: {self._c.reset}'
                        f'{member.username:<{max_length_member_name}}'
                        f'{self._c.yellow} | {color}State: {self._c.reset}'
                        f'{member.state}'
                    )
                print()

    def show_project_members(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{self._c.bright}Главное меню -> Проекты -> '
            f'Получить группы и участников проекта:'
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
                    color = (
                        self._c.blue
                        if member.state == 'active'
                        else self._c.red
                    )
                    print(
                        f'  {color}ID: {self._c.reset}{member.id}'
                        f'{self._c.yellow} | {color}Username: {self._c.reset}'
                        f'{member.username}{self._c.yellow} | '
                        f'{color}State: {self._c.reset}{member.state}'
                        f'{self._c.yellow} | {color}Access level: '
                        f'{self._c.reset}{member.access_level}'
                    )
            else:
                print('Группы:', end='')
                if not values:
                    print(' -')
                    continue
                print()
                for group in values:
                    print(
                        f'  {self._c.blue}ID: {self._c.reset}'
                        f'{group.id}{self._c.yellow} | '
                        f'{self._c.blue}Name: {self._c.reset}'
                        f'{group.name}{self._c.yellow} | '
                        f'{self._c.blue}Access level: {self._c.reset}'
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
                f'{self._c.red}При получении группы {group_id} '
                f'произошла ошибка: {group.error_msg}'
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
                print(f'{self._c.red}Нет скопированных проектов')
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
                    f"{self._c.red}При {word1} группы '{group.full_path}' "
                    f'({group.id}) {word2} с ID={project.id} произошла ошибка:'
                    f' {project.error_msg}'
                )
            else:
                print(
                    f"{self._c.green}Группа '{group.full_path}' "
                    f'c ID={group.id} {word3} {word2} c ID={project.id}'
                )

    def add_group_in_projects(self):
        self._user_service.state = UserState.PROJECTS
        print()
        print(
            f'{self._c.bright}Главное меню -> Проекты -> '
            f'Добавить группу в проекты:'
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
        print()
        print(
            f'{self._c.bright}Главное меню -> Проекты -> '
            f'Удалить группу из проектов:'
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
        print()
        print(f'{self._c.bright}Главное меню -> Проекты -> Форкнуть проект:')
        print('Введите ID проекта:')
        print('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        project = self._user_service.get_projects(project_id)[0]
        if project.error_msg:
            print(
                f'{self._c.red}При получении проекта {project_id} '
                f'произошла ошибка: {project.error_msg}'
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
                print(f'{self._c.red}Нет скопированных пользователей')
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
                    f'{self._c.red}При форке проекта с ID={project_id} для '
                    f'пользователя с ID={user_id} произошла ошибка: '
                    f'{project.error_msg}'
                )
            else:
                print(
                    f'{self._c.green}Сделан форк проекта с ID={project.id} '
                    f'для пользователя с ID={user_id}. ID нового проекта: '
                    f'{project.id}'
                )
        print()
        print('Скопировать новые проекты? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_projects = self._user_service.cache_projects(
                *map(lambda x: x[0], projects)
            )
            print(
                f'{self._c.green}Кол-во скопированных проектов: '
                f'{count_cache_projects}'
            )

    def run(self):
        while True:
            try:
                match self._user_service.state:
                    case UserState.MAIN_MENU:
                        self.show_main_menu()
                    # case UserState.CONNECTION:
                    #     self.show_connection_menu()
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
                    case UserState.USERS_CERTS:
                        self.create_user_certs()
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
                    case _:
                        print(f'{self._c.red}Непонятная команда')
                        self.show_main_menu()
            except GitlabGetError as e:
                print(f'{self._c.red}Ошибка: {e.error_message}')
            except ValueError as e:
                print(f'{self._c.red}Неверный формат ввода: {e}')
            except Exception as e:
                print(f'{self._c.red}Ошибка: {e}')
