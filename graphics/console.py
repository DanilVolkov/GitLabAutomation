from colorama import init
from gitlab import GitlabGetError
from loguru import logger

from core.enums import UserState
from core.models import ColorModel
from core.user_service import UserService
from infrastructure.logger_client import Logger


class ConsoleManager:
    """Консольный интерфейс."""

    def __init__(self, user_service: UserService, log: Logger):
        self._user_service = user_service
        self.c = ColorModel()
        self.log = log
        init(autoreset=True)

    def show_main_menu(self):
        self.log.info(f'\n{self.c.bold}Главное меню:{self.c.no}')
        self.log.info('  1. Пользователи')
        self.log.info('  2. Группы')
        self.log.info('  3. Проекты')
        self.log.info('  4. Сформировать отчет')
        self.log.info('  5. Выйти')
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
                self.log.info(
                    '\n\n=================='
                    '\n До новых встреч!'
                    '\n=================='
                )
                exit()
            case _:
                self.log.info(f'{self.c.red}Непонятная команда{self.c.no}')
                self._user_service.state = UserState.MAIN_MENU

    def show_users_menu(self):
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи:{self.c.no}'
        )
        self.log.info('  1. Получить пользователя')
        self.log.info('  2. Получить список пользователей')
        self.log.info('  3. Создать пользователей')
        self.log.info('  4. Удалить пользователей')
        self.log.info('  5. Блокировать пользователей')
        self.log.info('  6. Разблокировать пользователей')
        self.log.info('  0. Назад')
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
                self.log.info(f'{self.c.red}Непонятная команда{self.c.no}')
                self._user_service.state = UserState.USERS

    def show_user(self):
        self._user_service.state = UserState.USERS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Получить пользователя:{self.c.no}'
        )
        self.log.info('Введите ID пользователя:')
        self.log.info('  0. Назад')
        user_id = int(input('> '))

        if user_id == 0:
            return

        user = self._user_service.get_user_info(user_id)
        if user.error_msg:
            self.log.info(
                f'{self.c.red}При получении пользователя произошла ошибка: '
                f'{user.error_msg}{self.c.no}'
            )
            self._user_service.state = UserState.USERS_GET_USER
            return

        self.log.info(f'\n{self.c.bold}Информация:{self.c.no}')
        self.log.info(f'  {self.c.blue}ID: {self.c.no}{user.id}')
        self.log.info(f'  {self.c.blue}Username: {self.c.no}{user.username}')
        self.log.info(f'  {self.c.blue}State: {self.c.no}{user.state}')
        self.log.info(
            f'  {self.c.blue}Created at: {self.c.no}'
            f'{user.created_at.strftime("%d.%m.%Y %H:%M:%S")}'
        )
        self.log.info(
            f'  {self.c.blue}Last activity on: {self.c.no}'
            f'{
                user.last_activity.strftime("%d.%m.%Y")
                if user.last_activity
                else "-"
            }'
        )
        self.log.info(
            f'  {self.c.blue}Highest role: {self.c.no}{user.highest_role}'
        )
        self.log.info(
            f'  {self.c.blue}Sign in count: {self.c.no}{user.sign_in_count}'
        )

        if not user.projects:
            self.log.info(f'  {self.c.blue}User projects:{self.c.no} -')
        else:
            max_length_id = max(map(lambda p: len(str(p.id)), user.projects))
            max_length_name = max(
                map(lambda p: len(p.name_with_namespace), user.projects)
            )
            self.log.info(f'  {self.c.blue}User projects:{self.c.no}')
            for p in user.projects:
                msg = (
                    f'    {self.c.blue}ID: {self.c.no}'
                    f'{p.id:<{max_length_id}}{self.c.yellow} | {self.c.no}'
                    f'{self.c.blue}Name: {self.c.no}'
                    f'{p.name_with_namespace:<{max_length_name}}'
                )
                if p.forked_from_project:
                    msg += (
                        f'{self.c.yellow} | {self.c.no}'
                        f'{self.c.blue}Forked from project: {self.c.no}'
                        f'{p.forked_from_project.name_with_namespace} '
                        f'(ID={p.forked_from_project.id})'
                    )
                self.log.info(msg)

        if not user.groups:
            self.log.info(f'  {self.c.blue}User groups:{self.c.no} -')
        else:
            max_length_id = max(map(lambda g: len(str(g.id)), user.groups))
            max_length_name = max(map(lambda g: len(g.full_path), user.groups))
            self.log.info(f'  {self.c.blue}User groups:{self.c.no}')
            for g in user.groups:
                self.log.info(
                    f'    {self.c.blue}ID: {self.c.no}'
                    f'{g.id:<{max_length_id}}{self.c.yellow} | {self.c.no}'
                    f'{self.c.blue}Full path: {self.c.no}'
                    f'{g.full_path:<{max_length_name}}'
                )

    def show_users(self):
        self._user_service.state = UserState.USERS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Получить пользователей:{self.c.no}'
        )
        users = self._user_service.get_users()

        for user in users:
            color = self.c.blue if user.state == 'active' else self.c.red
            self.log.info(
                f'{color}ID: {self.c.no}{user.id} | '
                f'{color}Username: {self.c.no}'
                f'{user.username} | '
                f'{color}State: {self.c.no}{user.state}'
            )

    def create_users(self):
        self._user_service.state = UserState.USERS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Создать пользователя:{self.c.no}'
        )
        self.log.info('Введите кол-во пользователей:')
        count_users = int(input('> '))
        self.log.info(f'{self.c.grey}Создание пользователей...{self.c.no}')
        users = self._user_service.create_users(count_users)
        self.log.info(
            f'{self.c.bold}{self.c.green}Созданы пользователи '
            f'({len(users)}):{self.c.no}{self.c.no}'
        )
        for user in users:
            self.log.info(
                f'  {self.c.blue}ID: {self.c.no}{user.id};'
                f'  {self.c.blue}Username: {self.c.no}'
                f'{user.username}.'
            )
        self.log.info('\nСкопировать пользователей? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*users)
            self.log.info(
                f'{self.c.green}Кол-во скопированных пользователей: '
                f'{count_cache_users}{self.c.no}'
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
        self.log.info('Введите ID пользователей через пробел:')
        if self._user_service.get_cache_users():
            self.log.info(f'  -1. {string_menu}')
        self.log.info('  0. Назад')
        users_id = input('> ')
        self.log.info(f'{self.c.grey}{download_string}...{self.c.no}')

        if users_id == '0':
            return

        if users_id == '-1':
            if self._user_service.get_cache_users() is None:
                self.log.info(f'{self.c.red}Нет скопированных пользователей')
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
                self.log.info(
                    f'{self.c.red}При {word_error} пользователя с '
                    f'ID={user.id} произошла ошибка: {user.error_msg}'
                    f'{self.c.no}'
                )
            else:
                self.log.info(
                    f'{self.c.green}Пользователь с ID={user.id} '
                    f'{word_success}{self.c.no}'
                )

    def delete_users(self):
        self._user_service.state = UserState.USERS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Удалить пользователей:{self.c.no}'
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
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Блокировать пользователей:{self.c.no}'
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
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Пользователи -> '
            f'Разблокировать пользователей:{self.c.no}'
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
        self.log.info(f'\n{self.c.bold}Главное меню -> Группы:{self.c.no}')
        self.log.info('  1. Получить структуру групп')
        self.log.info('  2. Создать группу/подгруппу')
        self.log.info('  3. Удалить группу/подгруппу')
        self.log.info('  4. Получить участников группы')
        self.log.info('  5. Добавить участников в группу')
        self.log.info('  6. Удалить участников из группы')
        self.log.info('  0. Назад')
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
                self.log.info(f'{self.c.red}Непонятная команда{self.c.no}')
                self._user_service.state = UserState.GROUPS

    def show_group_structure(self):
        self._user_service.state = UserState.GROUPS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Получить структуру групп:{self.c.no}'
        )
        self.log.info(f'{self.c.grey}Получение структуры групп...{self.c.no}')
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
        self.log.info(f'\n{self.c.bold}Структура групп:{self.c.no}')
        for group in groups:
            self.log.info(
                f'{self.c.blue}ID: {self.c.no}'
                f'{group.id:<{max_length_id}} | '
                f'{self.c.blue}Name: {self.c.no}'
                f'{group.name:<{max_length_name}} | '
                f'{self.c.blue}Count members: {self.c.no}'
                f'{group.count_members}'
            )
            for subgroup in group.subgroups:
                self.log.info(
                    f'    -> {self.c.blue}ID: {self.c.no}'
                    f'{subgroup.id:<{max_subgroup_length_id}} | '
                    f'{self.c.blue}Name: {self.c.no}'
                    f'{subgroup.name:<{max_subgroup_length_name}} | '
                    f'{self.c.blue}Count members: {self.c.no}'
                    f'{subgroup.count_members}'
                )
            if group.subgroups:
                self.log.info()

    def create_group(self):
        self._user_service.state = UserState.GROUPS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Создать группу/подгруппу:{self.c.no}'
        )
        self.log.info('Введите название группы:')
        self.log.info('  0. Назад')
        group_name = input('> ')

        if group_name == '0':
            return

        self.log.info(
            'Введите id родительской группы или поставьте прочерк (-):'
        )
        parent_group_id = input('> ')

        if parent_group_id == '-':
            group = self._user_service.create_group(group_name)
            self.log.info(
                f'{self.c.green}Создана группа: {self.c.no}'
                f'{self.c.blue}ID: {self.c.no}{group.id} | '
                f'{self.c.blue}Name: {self.c.no}{group.name} | '
                f'{self.c.blue}Path: {self.c.no}{group.full_path}'
            )
        else:
            group = self._user_service.create_group(
                group_name, int(parent_group_id)
            )
            self.log.info(
                f'{self.c.green}Создана подгруппа: {self.c.no}'
                f'{self.c.blue}ID: {self.c.no}{group.id} | '
                f'{self.c.blue}Name: {self.c.no}{group.name} | '
                f'{self.c.blue}Path: {self.c.no}{group.full_path}'
            )

    def delete_group(self):
        self._user_service.state = UserState.GROUPS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Удалить группу/подгруппу:{self.c.no}'
        )
        self.log.info('Введите id группы/подгруппы для удаления:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.delete_group(group_id)
        if group.error_msg:
            self.log.info(
                f'{self.c.red}При удалении группы с ID={group_id} произошла '
                f'ошибка: {group.error_msg}{self.c.no}'
            )
            self._user_service.state = UserState.GROUPS_DELETE
        else:
            self.log.info(f'{self.c.green}Группа удалена{self.c.no}')

    def show_group_members(self):
        self._user_service.state = UserState.GROUPS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Получить участников группы:{self.c.no}'
        )
        self.log.info('Введите id группы:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id, get_members=True)
        if group.error_msg:
            self.log.info(
                f'{self.c.red}При получении группы {group_id} произошла '
                f'ошибка: {group.error_msg}{self.c.no}'
            )
            self._user_service.state = UserState.GROUPS_GET_MEMBERS
            return

        for member in group.members:
            color = self.c.blue if member.state == 'active' else self.c.red
            self.log.info(
                f'{color}ID: {self.c.no}{member.id} | '
                f'{color}Username: {self.c.no}'
                f'{member.username} | '
                f'{color}State: {self.c.no}{member.state}'
            )
        self.log.info('\nСкопировать участников? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_users = self._user_service.cache_users(*group.members)
            self.log.info(
                f'{self.c.green}Кол-во скопированных участников: '
                f'{count_cache_users}{self.c.no}'
            )

    def add_members_to_group(self):
        self._user_service.state = UserState.GROUPS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Добавить участников в группу:{self.c.no}'
        )
        self.log.info('Введите id группы/подгруппы:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        # group = self._user_service.get_group(group_id)
        # if group.error_msg:
        #     self.log.info(
        #         f'{self.c.red}При получении группы {group_id} произошла '
        #         f'ошибка: {group.error_msg}{self.c.no}'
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
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Группы -> '
            f'Удалить участников из группы:{self.c.no}'
        )
        self.log.info('Введите id группы/подгруппы:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))
        self.log.info(f'{self.c.grey}Удаление участников...{self.c.no}')

        if group_id == 0:
            return

        # group = self._user_service.get_group(group_id)
        # if group.error_msg:
        #     self.log.info(
        #         f'{self.c.red}При удалении группы {group_id} '
        #         f'произошла ошибка: {group.error_msg}{self.c.no}'
        #     )
        #     self._user_service.state = UserState.GROUPS_DELETE_MEMBER
        #     return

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
        self.log.info(f'\n{self.c.bold}Главное меню -> Проекты:{self.c.no}')
        self.log.info('  1. Получить список проектов')
        self.log.info('  2. Получить структуру проектов')
        self.log.info('  3. Получить группы и участников проекта')
        self.log.info('  4. Добавить группу в проекты')
        self.log.info('  5. Удалить группу из проектов')
        self.log.info('  6. Форкнуть проект')
        self.log.info('  0. Назад')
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
                self.log.info(f'{self.c.red}Непонятная команда{self.c.no}')
                self._user_service.state = UserState.PROJECTS

    def show_projects(self):
        self._user_service.state = UserState.PROJECTS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Проекты -> '
            f'Получить список проектов:{self.c.no}'
        )
        self.log.info(f'{self.c.grey}Получение списка проектов...{self.c.no}')
        projects = self._user_service.get_projects()

        for project in projects:
            self.log.info(
                f'{self.c.blue}ID: {self.c.no}{project.id} | '
                f'{self.c.blue}Name: {self.c.no}'
                f'{project.name_with_namespace}'
            )

    def show_project_structure(self):
        self._user_service.state = UserState.PROJECTS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Проекты -> '
            f'Получить структуру проектов:{self.c.no}'
        )
        self.log.info(
            f'{self.c.grey}Получение структуры проектов...{self.c.no}'
        )
        projects_structure = self._user_service.get_projects_structure()

        self.log.info(f'\n{self.c.bold}Структура проектов:{self.c.no}')
        for ps in projects_structure:
            self.log.info(
                f'{self.c.blue}ID: {self.c.no}{ps.id} | '
                f'{self.c.blue}Name: {self.c.no}'
                f'{ps.name_with_namespace}'
            )

            if not ps.members:
                self.log.info(f'{self.c.yellow}  Участники:{self.c.no} -')
            else:
                self.log.info(f'{self.c.yellow}  Участники:{self.c.no}')
            for member in ps.members:
                color = self.c.blue if member.state == 'active' else self.c.red
                self.log.info(
                    f'    {color}ID: {self.c.no}{member.id}'
                    f'{self.c.yellow} | {self.c.no}'
                    f'{color}Username: {self.c.no}{member.username}'
                    f'{self.c.yellow} | {self.c.no}'
                    f'{color}State: {self.c.no}{member.state}'
                    f'{self.c.yellow} | {self.c.no}'
                    f'{color}Access level: {self.c.no}{member.access_level}'
                )

            if not ps.groups:
                self.log.info(f'{self.c.yellow}  Группы:{self.c.no} -\n')
                continue
            self.log.info(f'{self.c.yellow}  Группы:{self.c.no}')
            max_length_id = max(map(lambda g: len(str(g.id)), ps.groups))
            max_length_name = max(map(lambda g: len(g.name), ps.groups))

            for g in ps.groups:
                self.log.info(
                    f'    {self.c.green}ID: {self.c.no}'
                    f'{g.id:<{max_length_id}}'
                    f'{self.c.yellow} | {self.c.no}'
                    f'{self.c.green}Name: {self.c.no}'
                    f'{g.name:<{max_length_name}}'
                    f'{self.c.yellow} | {self.c.no}'
                    f'{self.c.green}Access level: {self.c.no}'
                    f'{g.group_access_level}'
                )
            self.log.info()

    def show_project_members(self):
        self._user_service.state = UserState.PROJECTS
        self.log.info(
            f'\n{self.c.bold}Главное меню -> Проекты -> '
            f'Получить группы и участников проекта:{self.c.no}'
        )
        self.log.info('Введите ID проекта:')
        self.log.info('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        members = self._user_service.get_project_members(project_id)
        for key, values in members.items():
            if key == 'members':
                self.log.info('Участники:')
                for member in values:
                    color = (
                        self.c.blue if member.state == 'active' else self.c.red
                    )
                    self.log.info(
                        f'  {color}ID: {self.c.no}{member.id}'
                        f'{self.c.yellow} | {self.c.no}'
                        f'{color}Username: {self.c.no}{member.username}'
                        f'{self.c.yellow} | {self.c.no}'
                        f'{color}State: {self.c.no}{member.state}'
                        f'{self.c.yellow} | {self.c.no}'
                        f'{color}Access level: {self.c.no}'
                        f'{member.access_level}'
                    )
            else:
                if not values:
                    self.log.info('Группы: -')
                    continue
                self.log.info('Группы:')
                for group in values:
                    self.log.info(
                        f'  {self.c.blue}ID: {self.c.no}{group.id}'
                        f'{self.c.yellow} | {self.c.no}'
                        f'{self.c.blue}Name: {self.c.no}{group.name}'
                        f'{self.c.yellow} | {self.c.no}'
                        f'{self.c.blue}Access level: {self.c.no}'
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
        self.log.info('Введите ID группы:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        group = self._user_service.get_group(group_id)
        if group.error_msg:
            self.log.info(
                f'{self.c.red}При получении группы {group_id} '
                f'произошла ошибка: {group.error_msg}{self.c.no}'
            )
            self._user_service.state = next_state_error
            return

        self.log.info('Введите ID проектов через пробел:')
        cache_projects = self._user_service.get_cache_projects()
        if cache_projects:
            self.log.info(' -1. Вставить скопированные проекты')
        self.log.info('  0. Назад')
        project_ids = input('> ')

        if project_ids == '0':
            return

        if project_ids == '-1':
            if cache_projects is None:
                self.log.info(
                    f'{self.c.red}Нет скопированных проектов{self.c.no}'
                )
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
                self.log.info(
                    f"{self.c.red}При {word1} группы '{group.full_path}' "
                    f'({group.id}) {word2} с ID={project.id} произошла ошибка:'
                    f' {project.error_msg}{self.c.no}'
                )
            else:
                self.log.info(
                    f"{self.c.green}Группа '{group.full_path}' "
                    f'c ID={group.id} {word3} {word2} c ID={project.id}'
                    f'{self.c.no}'
                )

    def add_group_in_projects(self):
        self._user_service.state = UserState.PROJECTS
        self.log.info(
            f'{self.c.bold}Главное меню -> Проекты -> '
            f'Добавить группу в проекты:{self.c.no}'
        )
        self.log.info('Введите уровень доступа группы:')
        self.log.info('  1. Reporter')
        self.log.info('  2. Maintainer')
        self.log.info('  0. Назад')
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
        self.log.info(
            f'{self.c.bold}Главное меню -> Проекты -> '
            f'Удалить группу из проектов:{self.c.no}'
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
        self.log.info(
            f'{self.c.bold}Главное меню -> Проекты -> Форкнуть проект:'
            f'{self.c.no}'
        )
        self.log.info('Введите ID проекта:')
        self.log.info('  0. Назад')
        project_id = int(input('> '))

        if project_id == 0:
            return

        project = self._user_service.get_project_info(project_id)
        if project.error_msg:
            self.log.info(
                f'{self.c.red}При получении проекта {project_id} '
                f'произошла ошибка: {project.error_msg}{self.c.no}'
            )
            self._user_service.state = UserState.PROJECTS_FORK
            return

        self.log.info(
            'Введите название дополнительной ветки в новых проектах:'
        )
        self.log.info('  0. Назад')
        branch_name = input('> ')

        self.log.info('Введите ID пользователей через пробел:')
        cache_users = self._user_service.get_cache_users()
        if cache_users:
            self.log.info('  -1. Вставить скопированных пользователей')
        self.log.info('  0. Назад')
        user_ids = input('> ')

        if user_ids == '0':
            return

        if user_ids == '-1':
            if cache_users is None:
                self.log.info(
                    f'{self.c.red}Нет скопированных пользователей{self.c.no}'
                )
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
                self.log.info(
                    f'{self.c.red}При форке проекта с ID={project_id} для '
                    f'пользователя с ID={user_id} произошла ошибка: '
                    f'{project.error_msg}{self.c.no}'
                )
            else:
                self.log.info(
                    f'{self.c.green}Сделан форк проекта с ID={project.id} '
                    f'для пользователя с ID={user_id}. ID нового проекта: '
                    f'{project.id}{self.c.no}'
                )
        self.log.info('\nСкопировать новые проекты? (1 - да, 0 - нет):')
        choice = int(input('> '))
        if choice == 1:
            count_cache_projects = self._user_service.cache_projects(
                *map(lambda x: x[0], projects)
            )
            self.log.info(
                f'{self.c.green}Кол-во скопированных проектов: '
                f'{count_cache_projects}{self.c.no}'
            )

    def generate_excel_order(self):
        self._user_service.state = UserState.MAIN_MENU
        self.log.info(
            f'{self.c.bold}Главное меню -> Сформировать отчет:{self.c.no}'
        )
        self.log.info('Выберите курс:')
        self.log.info('  1. Базовый Python')
        self.log.info('  0. Назад')
        course = int(input('> '))

        if course == 0:
            return

        self.log.info('Введите ID группы студентов:')
        self.log.info('  0. Назад')
        group_id = int(input('> '))

        if group_id == 0:
            return

        self._user_service.set_course_order(course)

        self.log.info(f'{self.c.grey}Получение данных из GitLab...{self.c.no}')
        self._user_service.get_data_from_gitlab(group_id)
        self.log.info(f'{self.c.green}Данные из GitLab получены{self.c.no}')

        self.log.info(f'{self.c.grey}Создание отчета...{self.c.no}')
        self._user_service.create_excel_order()
        self.log.info(f'{self.c.green}Отчет создан{self.c.no}')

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
                        self.log.info(
                            f'{self.c.red}Непонятная команда{self.c.no}'
                        )
                        self.show_main_menu()
            except GitlabGetError as e:
                logger.error(f'Ошибка: {e.error_message}')
            except ValueError as e:
                logger.error(f'Неверный формат ввода: {e}')
            except KeyboardInterrupt:
                self.log.info(
                    '\n\n=================='
                    '\n До новых встреч!'
                    '\n=================='
                )
                exit()
            except Exception as e:
                logger.error(f'Ошибка: {e}')
