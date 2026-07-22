import os
import shutil

from loguru import logger
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from core.models import TableColumns, Homework


class ExcelOrder:
    def __init__(self, path):
        self.path = path
        self.wb = None
        self.ws = None
        self.table_columns = None

    def backup(self):
        new_path = self.path.replace('.xlsx', '') + ' backup.xlsx'
        shutil.copy2(self.path, new_path)

    def load(self):
        if not os.path.exists('data/users_order.json'):
            raise FileNotFoundError(
                f'Файл users_order.json не найден'
            )

        self.wb =  load_workbook(self.path)
        self.ws = self.wb.active

    def define_columns(self):
        table_columns = TableColumns(
            full_name='A',
            gitlab='B'
        )
        columns = []
        cell_value = ''
        new_cell_value = ''
        homework = Homework()

        for col in range(3, self.ws.max_column + 1):
            cell_1 = self.ws.cell(row=1, column=col)
            cell_2 = self.ws.cell(row=2, column=col)
            col_letter = get_column_letter(col)

            new_cell_value = cell_1.value
            if new_cell_value != cell_value:
                cell_value = new_cell_value



            columns.append((col_letter, cell_1.value, cell_2.value))


        print(columns)

