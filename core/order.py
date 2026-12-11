import json
import os
import re
from dataclasses import asdict
from datetime import datetime, timezone

from environs import Env
from openpyxl import load_workbook
from tabulate import tabulate

from core.enums import C
from core.models import MemberModel, UserOrderModel
from graphics.excel_order import ExcelOrder
from infrastructure.gitlab_client import GitLabClient


class Order:
    def __init__(self, gitlab_client: GitLabClient, admin_ids: list[int]):
        self._gitlab_client = gitlab_client
        self._students_path = None
        self._deadlines_path = None
        self._excel_order_path = None
        self._admin_ids = admin_ids

    def set_paths(self, students_path, deadlines_path, excel_order_path):
        self._students_path = students_path
        self._deadlines_path = deadlines_path
        self._excel_order_path = excel_order_path

    def _get_data_students(self) -> dict:
        if not os.path.exists(self._students_path):
            raise FileNotFoundError(f'Файл {self._students_path} не найден')

        try:
            wb = load_workbook(
                self._students_path,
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
            print(f'{C.RED}{e}{C.RESET}')
        finally:
            wb.close()

    def _get_deadlines(self) -> dict[str, datetime]:
        if not os.path.exists(self._deadlines_path):
            raise FileNotFoundError(f'Файл {self._deadlines_path} не найден')

        try:
            wb = load_workbook(
                self._deadlines_path,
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
            print(f'{C.RED}{e}{C.RESET}')
        finally:
            wb.close()

    @staticmethod
    def _fmt_jobs(success, total):
        if total == 0:
            return '—'
        return f'{"✓" if success == total else "✗"} {success}/{total}'

    def _analyze_homeworks(self, hw_projects, user_order):
        task_pattern = re.compile(r'[(\d+)]')
        hw_deadlines = self._get_deadlines()
        rows = []
        for p in hw_projects:
            try:
                hw_lint = '—'
                deadline = '—'
                tests_total = tests_success = 0
                opt_tests_total = opt_tests_success = 0

                project_name = p.name.lower().split()[-1]
                user_order.homeworks[project_name] = {  # noqa
                    't': None,
                    'lint': None,
                    'mr': None,
                }

                # print(f'Анализ {p.name}...')

                mrs = self._gitlab_client.get_project_mr(p)
                latest_mr = None
                if mrs:
                    latest_mr = mrs[0]

                pipelines = self._gitlab_client.get_project_pipelines(p)
                mr_pipeline = None
                if latest_mr:
                    for pipeline in pipelines:
                        if pipeline.sha == latest_mr.sha:
                            mr_pipeline = pipeline
                            break

                # print(f'  MR | {latest_mr.state if latest_mr else None}')
                # print(
                #     f'  Pipeline | '
                #     f'{mr_pipeline.status if mr_pipeline else None}'
                # )

                if latest_mr:
                    user_order.homeworks[project_name]['mr'] = latest_mr.state

                if mr_pipeline:
                    jobs = mr_pipeline.jobs.list(all=True)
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

                                if 'optional' in filtered_job.name:
                                    opt_tests_total += 1
                                    if filtered_job.status == 'success':
                                        opt_tests_success += 1
                                else:
                                    tests_total += 1
                                    if filtered_job.status == 'success':
                                        tests_success += 1
                            else:
                                print(
                                    f'{C.YELLOW}Номер дз не распознан: '
                                    f'{filtered_job.name}{C.RESET}'
                                )
                        if 'lint' in filtered_job.name:
                            user_order.homeworks[project_name]['lint'] = (
                                filtered_job.status
                            )
                            hw_lint = filtered_job.status
                        # print(
                        #     f'  {filtered_job.name}: {filtered_job.status}'
                        # )

                if (
                    latest_mr
                    and latest_mr.state in ['opened', 'merged']
                    and mr_pipeline
                    # and latest_pipeline.status == 'success'
                ):
                    pipeline_datetime = datetime.fromisoformat(
                        mr_pipeline.created_at
                    )
                    hw_deadline = hw_deadlines.get(project_name)
                    if hw_deadline:
                        if pipeline_datetime <= hw_deadline.replace(
                            tzinfo=timezone.utc
                        ):
                            user_order.homeworks[project_name]['t'] = 1
                            deadline = '✓'
                        else:
                            user_order.homeworks[project_name]['t'] = 0
                            deadline = '✗'
                        # print(
                        #     f'  deadline: '
                        #     f'{user_order.homeworks[project_name]["t"]}'
                        # )

                rows.append([
                    p.name,
                    latest_mr.state if latest_mr else '—',
                    mr_pipeline.status if mr_pipeline else '—',
                    hw_lint,
                    self._fmt_jobs(tests_success, tests_total),
                    self._fmt_jobs(opt_tests_success, opt_tests_total),
                    deadline,
                ])

                print(f'{C.GREY}[{p.name.split()[-1]}]{C.RESET}', end=' ')

            except Exception as e:
                user_order.error_msg = str(e)
                print(f'{C.RED}{e}{C.RESET}')
                with open('errors.txt', 'a+', encoding='utf-8') as f:
                    f.write(f'{str(e)}\n')

        headers = ['Проект', 'MR', 'Pipeline', 'Lint', 'Tests', 'Optional',
                   'Дедлайн']

        print('\n' + tabulate(
            rows,
            headers=headers,
            tablefmt='rounded_outline',
            stralign='left'
        ))

    def create_excel_order(self):
        env = Env()
        env.read_env()
        excel_order = ExcelOrder(self._excel_order_path, env('URL'))
        excel_order.backup()
        excel_order.load()
        excel_order.define_columns()
        excel_order.set_values()
        excel_order.close()

    def get_data_from_gitlab(self, group_id: int):
        group = self._gitlab_client.get_group(group_id)
        members = self._gitlab_client.get_group_members(group)
        members = list(filter(lambda m: m.id not in self._admin_ids, members))
        print(f'Кол-во полученных студентов в группе: {len(members)}')
        students_mapping = self._get_data_students()
        print(f'Кол-во полученных студентов из файла: {len(students_mapping)}')

        gitlab_usernames = {member.username for member in members}
        mapping_usernames = set(students_mapping.keys())

        if len(gitlab_usernames) != len(mapping_usernames):
            diff = gitlab_usernames ^ mapping_usernames
            print(
                f'{C.YELLOW}Обнаружено несовпадение студентов между '
                'файлом и группой:\n'
                f'{"\n".join(diff)}{C.RESET}'
            )

        filter_members = list(
            filter(lambda m: m.username in mapping_usernames, members)
        )
        filter_usernames = list(map(lambda m: m.id, filter_members))
        filter_users = list(
            filter(
                lambda u: u.id in filter_usernames,
                self._gitlab_client.get_users(),
            )
        )

        project_pattern = re.compile(r'base python hw\d+', re.IGNORECASE)

        results: list[UserOrderModel] = []

        for user in filter_users:
            user_order = UserOrderModel(
                full_name=students_mapping.get(user.username),
                user=MemberModel(
                    id=user.id, username=user.username, state=user.state
                ),
                homeworks={},
            )
            try:
                print(f'Получение проектов пользователя {user.username}...')
                projects = self._gitlab_client.get_user_projects(
                    user, all_obj=True
                )
                hw_projects = list(
                    filter(lambda p: project_pattern.match(p.name), projects)
                )
                print(
                    f'{C.GREEN}Получено {len(projects)} проектов. '
                    f'Из них {len(hw_projects)} дз{C.RESET}'
                )
                print('Анализ дз...')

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
                print(f'{C.RED}{e}{C.RESET}')
