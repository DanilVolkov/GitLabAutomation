import json
import os
import re
from dataclasses import asdict
from datetime import datetime, timezone

from environs import Env
from loguru import logger
from openpyxl import load_workbook

from core.enums import UserState
from core.error_msg import ErrorMessage
from core.group import Group
from core.models import (
    UserOrderModel,
)
from core.user import User
from graphics.excel_order import ExcelOrder
from infrastructure.gitlab_client import GitLabClient


class UserService(User, Group):
    def __init__(
        self,
        gitlab_client: GitLabClient,
        admin_ids: list[int],
        students_file_bp: str,
        deadlines_file_bp: str,
        excel_order_bp: str,
    ):
        User.__init__(self, gitlab_client, admin_ids)
        Group.__init__(self, gitlab_client, admin_ids)
        self._gitlab_client = gitlab_client
        self.state = UserState.MAIN_MENU
        self._admin_ids = admin_ids
        self._students_file_bp = students_file_bp
        self._deadlines_file_bp = deadlines_file_bp
        self._excel_order_base_python_bp = excel_order_bp
        self.__cache_projects = None
        self.get_error_msg = ErrorMessage().get_error_message

    def connect_to_gitlab(self):
        """Выполняет подключение к GitLab"""
        self._gitlab_client.connect()

    def _get_data_students(self) -> dict:
        if not os.path.exists(self._students_file_bp):
            raise FileNotFoundError(f'Файл {self._students_file_bp} не найден')

        try:
            wb = load_workbook(
                self._students_file_bp,
                data_only=True,
                read_only=True,
            )
            ws = wb.active
            students_mapping = {}

            for row in ws.iter_rows(min_row=2, values_only=True):
                full_name = row[0]
                username = row[1]
                if full_name and username:
                    full_name = str(full_name).strip()
                    username = str(username).strip()
                    students_mapping[username] = full_name

            return students_mapping
        except Exception as e:
            logger.error(e)
        finally:
            wb.close()

    def _get_deadlines(self) -> dict[str, datetime]:
        if not os.path.exists(self._deadlines_file_bp):
            raise FileNotFoundError(
                f'Файл {self._deadlines_file_bp} не найден'
            )

        try:
            wb = load_workbook(
                self._deadlines_file_bp,
                data_only=True,
                read_only=True,
            )
            ws = wb.active
            deadline_mapping = {}

            for row in ws.iter_rows(min_row=2, values_only=True):
                hw = row[0]
                deadline = row[1]
                if hw and deadline:
                    hw = str(hw).strip()
                    deadline_mapping[hw] = deadline

            return deadline_mapping
        except Exception as e:
            logger.error(e)
        finally:
            wb.close()

    def _analyze_homeworks(self, hw_projects, user_order):
        task_pattern = re.compile(r'[(\d+)]')

        hw_deadlines = self._get_deadlines()

        for p in hw_projects:
            try:
                project_name = p.name.lower().split()[-1]
                user_order.homeworks[project_name] = {  # noqa
                    't': None,
                    'lint': None,
                    'mr': None,
                }

                logger.debug(f'Анализ "{p.name}"...')

                mrs = p.mergerequests.list(state='all', target_branch='main')
                latest_mr = None
                if mrs:
                    latest_mr = mrs[0]

                pipelines = p.pipelines.list(
                    get_all=True, sort='desc', per_page=1
                )
                latest_pipeline = None
                if pipelines:
                    latest_pipeline = pipelines[0]

                logger.debug(
                    f'  MR | {latest_mr.state if latest_mr else None}'
                )
                logger.debug(
                    f'  Pipeline | '
                    f'{latest_pipeline.status if latest_pipeline else None}'
                )

                if latest_mr:
                    user_order.homeworks[project_name]['mr'] = latest_mr.state

                if latest_pipeline:
                    jobs = latest_pipeline.jobs.list(all=True)
                    filtered_jobs = list(
                        filter(
                            lambda j: 'tests' in j.name or 'lint' in j.name,
                            jobs,
                        )
                    )

                    for filtered_job in filtered_jobs:
                        if 'tests' in filtered_job.name:
                            match = task_pattern.search(filtered_job.name)
                            if match:
                                task_number = match.group()
                                user_order.homeworks[project_name][
                                    task_number
                                ] = filtered_job.status
                            else:
                                logger.warning(
                                    f'Номер дз не распознан: '
                                    f'{filtered_job.name}'
                                )
                        if 'lint' in filtered_job.name:
                            user_order.homeworks[project_name]['lint'] = (
                                filtered_job.status
                            )
                        logger.debug(
                            f'  {filtered_job.name}: {filtered_job.status}'
                        )

                if (
                    latest_mr
                    and latest_mr.state in ['opened', 'merged']
                    and latest_pipeline
                    # and latest_pipeline.status == 'success'
                ):
                    pipeline_datetime = datetime.fromisoformat(
                        latest_pipeline.created_at
                    )
                    hw_deadline = hw_deadlines.get(project_name)
                    if hw_deadline:
                        if pipeline_datetime <= hw_deadline.replace(
                            tzinfo=timezone.utc
                        ):
                            user_order.homeworks[project_name]['t'] = 1
                        else:
                            user_order.homeworks[project_name]['t'] = 0

            except Exception as e:
                user_order.error_msg = str(e)
                logger.error(str(e))

    def create_excel_order(self):
        env = Env()
        env.read_env()
        excel_order = ExcelOrder(self._excel_order_base_python_bp, env('URL'))
        excel_order.backup()
        excel_order.load()
        excel_order.define_columns()
        excel_order.set_values()
        excel_order.close()

    def get_data_from_gitlab(self, group_id: int, course: int):
        # TODO: добавить путь к файлам в зависимости от курса
        members = self._get_group_members(group_id)
        members = list(filter(lambda m: m.id not in self._admin_ids, members))
        logger.debug(f'Кол-во полученных студентов в группе: {len(members)}')
        students_mapping = self._get_data_students()
        logger.debug(
            f'Кол-во полученных студентов из файла: {len(students_mapping)}'
        )

        gitlab_usernames = {member.username for member in members}
        mapping_usernames = set(students_mapping.keys())

        if len(gitlab_usernames) != len(mapping_usernames):
            diff = gitlab_usernames ^ mapping_usernames
            logger.warning(
                'Обнаружено несовпадение студентов между файлом и группой:\n'
                f'{"\n".join(diff)}'
            )

        filter_members = list(
            filter(lambda m: m.username in mapping_usernames, members)
        )
        project_pattern = re.compile(r'base python hw\d+', re.IGNORECASE)

        results: list[UserOrderModel] = []

        for user in filter_members:
            user_order = UserOrderModel(
                full_name=students_mapping.get(user.username),
                user=user,
                homeworks={},
            )
            try:
                logger.debug(
                    f'Получение проектов пользователя {user.username}...'
                )
                projects = self._gitlab_client.get_user_projects(user.id)
                hw_projects = list(
                    filter(lambda p: project_pattern.match(p.name), projects)
                )
                logger.debug(
                    f'Получено {len(projects)} проектов. '
                    f'Из них {len(hw_projects)} дз'
                )

                self._analyze_homeworks(hw_projects, user_order)

                results.append(user_order)

                with open('data/users_order.json', 'w', encoding='utf-8') as f:
                    json.dump(
                        [asdict(user) for user in results],
                        f,
                        ensure_ascii=False,
                        indent=4,
                    )

            except Exception as e:
                logger.error(str(e))
