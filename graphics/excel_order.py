import json
import os
import re
import shutil

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font
from openpyxl.utils import column_index_from_string, get_column_letter

from core.models import Homework, MemberModel, TableColumns, UserOrder


class ExcelOrder:
    def __init__(self, path, gitlab_url: str):
        self.path = path
        self._wb = None
        self._ws = None
        self.table_columns = None
        self.gitlab_url = gitlab_url

    def backup(self):
        new_path = self.path.replace('.xlsx', '') + ' backup.xlsx'
        shutil.copy2(self.path, new_path)

    def load(self):
        self._wb = load_workbook(self.path)
        self._ws = self._wb.active

    def define_columns(self):
        self.table_columns = TableColumns(
            full_name='A', gitlab='B', homeworks={}
        )

        cell_value = ''

        for col in range(3, self._ws.max_column + 1):
            cell_1 = self._ws.cell(row=1, column=col)
            cell_2 = self._ws.cell(row=2, column=col)
            col_letter = get_column_letter(col)

            if cell_1.value is not None and cell_1.value != cell_value:
                cell_value = cell_1.value
                homework = Homework(tasks={})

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

    def set_values(self):
        if not os.path.exists('data/users_order.json'):
            raise FileNotFoundError('Файл users_order.json не найден')

        with open('data/users_order.json', 'r', encoding='utf-8') as f:
            data = json.load(f)

        order_users = [UserOrder(**item) for item in data]
        for order in order_users:
            order.user = MemberModel(**order.user)

        print(self.table_columns)
        for order in order_users:
            print(order)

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
            f = False
            if order.full_name not in full_names_exists:
                cell = self._ws[f'{self.table_columns.full_name}{max_row}']
                cell.value = order.full_name
                cell.alignment = Alignment(
                    horizontal='left', vertical='center'
                )
                f = True

            gitlab_link_user = f'{self.gitlab_url}/{order.user.username}'
            if gitlab_link_user not in gitlab_links_exists:
                if order.full_name in full_names_exists:
                    cell = self._ws[
                        f'{self.table_columns.gitlab}{full_names_exists[order.full_name]}'
                    ]
                else:
                    cell = self._ws[f'{self.table_columns.gitlab}{max_row}']
                cell.value = order.user.username
                cell.hyperlink = gitlab_link_user
                cell.alignment = Alignment(
                    horizontal='center', vertical='center'
                )
                cell.font = Font(color='0000FF', underline='single')

            if f:
                max_row += 1

            self._wb.save(self.path)

    def close(self):
        self._wb.close()
