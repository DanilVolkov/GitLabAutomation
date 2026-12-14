import json
import os
import re
import shutil

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import column_index_from_string, get_column_letter

from core.enums import C
from core.models import (
    ExcelColorModel,
    HomeworkModel,
    MemberModel,
    TableColumnsModel,
    UserOrderModel,
)


class ExcelOrder:
    def __init__(self, path, gitlab_url: str):
        self.path = path
        self._wb = None
        self._ws = None
        self.table_columns = None
        self.gitlab_url = gitlab_url

    def backup(self):
        print('Создание бэкапа...')
        new_path = self.path.replace('.xlsx', '') + ' backup.xlsx'
        shutil.copy2(self.path, new_path)
        print(f'{C.GREEN}Бэкап создан{C.RESET}')

    def load(self):
        if not os.path.exists(self.path):
            raise FileNotFoundError(f'Файл {self.path} не найден')

        self._wb = load_workbook(self.path)
        self._ws = self._wb.active
        print(f'{C.GREEN}Таблица загружена{C.RESET}')

    def define_columns(self):
        print('Анализ столбцов...')
        self.table_columns = TableColumnsModel(
            full_name='A', gitlab='B', homeworks={}
        )

        cell_value = ''

        for col in range(3, self._ws.max_column + 1):
            cell_1 = self._ws.cell(row=1, column=col)
            cell_2 = self._ws.cell(row=2, column=col)
            col_letter = get_column_letter(col)

            if cell_1.value is not None and cell_1.value != cell_value:
                cell_value = cell_1.value
                homework = HomeworkModel(tasks={})

            match = re.search(r'ДЗ (\d+)', cell_value)
            if match:
                if homework.name is None:
                    homework.name = f'hw{match.group(1)}'
                    if homework.name not in self.table_columns.homeworks:
                        self.table_columns.homeworks[homework.name] = homework

                if cell_2.value == 't':
                    homework.t = col_letter

                if cell_2.value == 'lint':
                    homework.lint = col_letter

                if cell_2.value == 'mr':
                    homework.mr = col_letter

                cell_value_2 = str(cell_2.value)
                if re.search(r'^\d+\**$', cell_value_2):
                    task_num = int(cell_value_2.strip('*'))
                    task_diff = cell_value_2.count('*')
                    homework.tasks[task_num] = {
                        'col': col_letter,
                        'difficult': task_diff if task_diff != 0 else 1,
                    }
        print(f'{C.GREEN}Анализ столбцов проведен{C.RESET}')

    def set_values(self):
        print('Внесение данных...')
        if not os.path.exists('data/users_order.json'):
            raise FileNotFoundError('Файл users_order.json не найден')

        with open('data/users_order.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        colors = ExcelColorModel()

        order_users = [UserOrderModel(**item) for item in data]
        for order in order_users:
            order.user = MemberModel(**order.user)

        col_full_name_idx = column_index_from_string(
            self.table_columns.full_name
        )
        col_gitlab_idx = column_index_from_string(self.table_columns.gitlab)

        full_names_exists = {}
        gitlab_links_exists = {}
        for row_idx, row in enumerate(
            self._ws.iter_rows(
                min_row=3,
                min_col=col_full_name_idx,
                max_col=col_gitlab_idx,
                values_only=True,
            ),
            start=3,
        ):
            if row[0] is not None:
                full_names_exists[row[0]] = row_idx
            if row[1] is not None:
                gitlab_links_exists[row[1]] = row_idx

        max_row = self._ws.max_row + 1

        for order in order_users:
            if order.full_name not in full_names_exists:
                cell = self._ws[f'{self.table_columns.full_name}{max_row}']
                cell.value = order.full_name
                cell.alignment = Alignment(
                    horizontal='left', vertical='center'
                )
                max_row += 1
                row_num = max_row
            else:
                row_num = full_names_exists[order.full_name]

            gitlab_link_user = f'{self.gitlab_url}/{order.user.username}'
            if gitlab_link_user not in gitlab_links_exists:
                cell = self._ws[f'{self.table_columns.gitlab}{row_num}']
                cell.value = order.user.username
                cell.hyperlink = gitlab_link_user
                cell.alignment = Alignment(
                    horizontal='center', vertical='center'
                )
                cell.font = Font(color='0000FF', underline='single')

            for hw_num, hw_pipe in order.homeworks.items():
                if hw_num in ['hw1', 'hw2', 'hw3']:
                    continue

                for key, value in hw_pipe.items():
                    if value is None:
                        continue

                    difficult = None
                    if self.table_columns.homeworks.get(hw_num) is None:
                        print(
                            f'{C.YELLOW}Столбец "{hw_num}" не найден в '
                            f'таблице{C.RESET}'
                        )
                        continue
                    if hasattr(self.table_columns.homeworks[hw_num], key):
                        col_letter = getattr(
                            self.table_columns.homeworks[hw_num], key
                        )
                    elif (
                        key.isdigit()
                        and int(key)
                        in self.table_columns.homeworks[hw_num].tasks
                    ):
                        col_letter = self.table_columns.homeworks[
                            hw_num
                        ].tasks[int(key)]['col']
                        difficult = self.table_columns.homeworks[hw_num].tasks[
                            int(key)
                        ]['difficult']
                    else:
                        print(
                            f'{C.YELLOW}Столбец "{key}" не найден. '
                            f'ДЗ: {hw_num}{C.RESET}'
                        )
                        continue

                    if key.isdigit() and difficult:
                        result = 0 if value == 'failed' else difficult
                    # Дедлайн засчитывается, если выполнены все обязательные
                    # задачи
                    elif key == 't' and isinstance(value, int) and value == 1:
                        tasks_result = {
                            int(k): v[0]
                            for k, v in hw_pipe.items()
                            if k.isdigit()
                        }
                        tasks_difficult = {
                            k: v['difficult']
                            for k, v in self.table_columns.homeworks[
                                hw_num
                            ].tasks.items()
                        }
                        result = value
                        for task, diff in tasks_difficult.items():
                            if (
                                task in tasks_result
                                and tasks_result[task] != 's'
                                and diff == 1
                            ):
                                result = 0
                                break
                    else:
                        if isinstance(value, str):
                            if value == 'success':
                                result = 'ok'
                            elif value == 'skipped':
                                result = 's'
                            else:
                                result = value[0]
                        else:
                            result = value

                    cell = self._ws[f'{col_letter}{row_num}']
                    cell.value = result
                    cell.alignment = Alignment(
                        horizontal='center', vertical='center'
                    )
                    if (
                        isinstance(result, str)
                        and result.isdigit()
                        or isinstance(result, int)
                    ):
                        if int(result) == 0:
                            if difficult and difficult > 1:
                                color = colors.light_yellow
                            else:
                                color = colors.red
                            if hw_num == 'hw8' and key == '4':
                                color = colors.light_yellow
                        else:
                            color = colors.green
                        cell.fill = color
                    else:
                        match result:
                            case 'ok':
                                cell.fill = colors.green
                            case 's':
                                cell.fill = colors.yellow
                            case 'f':
                                cell.fill = colors.red
                            case 'o':
                                cell.fill = colors.blue
                            case 'm':
                                cell.fill = colors.green

            self._wb.save(self.path)
        print(f'{C.GREEN}Внесение данных завершено{C.RESET}')

    def close(self):
        self._wb.close()
