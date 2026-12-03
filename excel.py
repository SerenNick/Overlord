import errno

import wx
import time
from os.path import join, exists
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from openpyxl.styles import Font, PatternFill, Border, Side
from configs import default_dir, KEYS


class Excel:
    def __init__(self, utility):
        super(Excel, self).__init__()
        self.utility = utility
        thin = Side(style='thin')
        self.border = Border(left=thin, right=thin, top=thin, bottom=thin)

        self.new_row_fill = PatternFill(
            start_color="FFCCFF",
            end_color="FFCCFF",
            fill_type="solid",
            )


    def agent_to_excel(self, agent_list):
        path = self.utility.prnt.inputPath.GetValue()
        if path == '':
            path = default_dir
        xl_name = self.utility.prnt.xl_name + '.xlsx'
        xl_path = join(path, xl_name)
        self.utility.add_info('-'*90)

        exist_xl = self.existing_excel(path, xl_path, xl_name)
        if exist_xl is False:
            return
        if isinstance(exist_xl, str):
            xl_path = exist_xl

        if not self.excel_open_check(xl_path, xl_name):
            return

        counter = 0
        total = len(agent_list)

        wb = load_workbook(xl_path)
        sheet = wb.active

        for agent in agent_list:
            inn = agent[2]
            name = agent[1]
            if not agent[1]:
                name = agent[0]
            counter +=1
            percent = counter / total * 100

            if not self.agent_checker(sheet, inn, name, counter, total):
                self.utility.sb_set(0, f'Агент {counter} из {total} ({percent:.2f}%)')
                self.utility.add_info(f'{counter}. Агент с ИНН: {inn} ({name}) добавлен в таблицу')
                sheet.append(agent)

                new_row = sheet.max_row
                for col in range(1, len(agent) + 1):
                    cell = sheet.cell(row=new_row, column=col)
                    cell.fill = self.new_row_fill
                    cell.border = self.border
        self.cell_formatting(sheet)
        wb.save(xl_path)

        self.utility.add_info(f'{'-'*30} Данные успешно внесены {'-' * 30}')

    def agent_checker(self, wb_sheet, agent_inn, agent_name, counter, total):
        for row in wb_sheet.iter_rows(min_col=3, max_col=3, values_only=True):
            percent = counter / total * 100
            self.utility.sb_set(0, f'Агент {counter} из {total} ({percent:.2f}%)')
            cell = row[0]

            if cell is None:
                continue

            if isinstance(cell, (int, float, str)):
                if cell == agent_inn:
                    self.utility.add_info(f'{counter}. Агент с ИНН: {str(cell)} ({agent_name}) уже в таблице')
                    return True

        return False

    def existing_excel(self, path, xl_path, xl_name):
        if not exists(xl_path):
            try:
                self.create_excel(path, xl_path, xl_name)
                return True

            except (IOError, OSError, PermissionError):
                self.utility.add_info(f'Нет прав для создания файла в директории:\n"{path}"')
                self.utility.add_info('-'*90)
                self.utility.sb_set('r', f'Нет прав в директории:\n{path}')

            except Exception as e:
                self.utility.add_info(f'Ошибка создания файла: {e}')
                self.utility.add_info('-'*90)
                self.utility.sb_set('r',f'Ошибка создания файла: {e}')

        else:
            self.utility.add_info(f'Работа с файлом: {xl_path}')
            self.utility.sb_set(0, f'Работа с файлом: {xl_path}')
            return True

        dlg = wx.MessageDialog(
            self.utility.prnt,
            f'Не удалось создать файл по пути:\n{path}\n\n'
            f'Создать файл в директории по умолчанию?\n{default_dir}',
            'Ошибка создания файла',
            wx.YES_NO | wx.ICON_QUESTION
            )

        answer = dlg.ShowModal()
        dlg.Destroy()
        if answer == wx.ID_YES:
            default_path = join(default_dir, xl_name)
            self.utility.prnt.inputPath.SetValue(default_dir)
            try:
                if not exists(default_path):
                    self.create_excel(default_dir, default_path, xl_name)
                else:
                    self.utility.add_info(f'Работа с файлом: {default_path}')
                    self.utility.sb_set(0, f'Работа с файлом: {default_path}')
                return default_path

            except Exception as e:
                self.utility.add_info(f'Не удалось создать файл и в директории по умолчанию: {e}')
                self.utility.sb_set('r', f'Не удалось создать файл: {e}')
                return False

        self.utility.add_info('Создание файла отменено. Программа остановлена.')
        self.utility.sb_set('r', 'Программа остановлена: файл не создан')
        self.utility.prnt.mainPanel.Enable()
        return False

    def excel_open_check(self, xl_path, xl_name):
        for attempt in range(5):
            try:
                with open(xl_path, 'r+b'):
                    return True

            except (IOError, OSError) as e:
                if e.errno == errno.EACCES:
                    self.utility.add_info(f'Закройте {xl_name}')
                    for i in range(5, 0, -1):
                        self.utility.sb_set('y', f'Закройте {xl_name}. Программа продолжит работу через {i} с')
                        wx.Yield()
                        time.sleep(1)
                elif e.errno == errno.ENOENT:
                    return True

        self.utility.sb_set('r', f'Программа остановлена. {xl_name} не был закрыл')
        self.utility.add_info(f'Программа остановлена, {xl_name} не был закрыл')
        self.utility.prnt.mainPanel.Enable()
        return False

    def cell_formatting(self, sheet):
        for cell in sheet[get_column_letter(3)]:
            if isinstance(cell.value, (int, float)) and len(str(int(cell.value))) <= 10:
                cell.number_format = '0000000000'
        for cell in sheet[get_column_letter(4)]:
            if isinstance(cell.value, (int, float)) and len(str(int(cell.value))) <= 10:
                cell.number_format = '000000000'

        for column in sheet.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = (max_length + 2) * 1.2
            sheet.column_dimensions[column_letter].width = adjusted_width

    def create_excel(self, path, xl_path, xl_name):
        tbl_heads = []
        wb = Workbook()
        sheet = wb.active
        for head in KEYS:
            tbl_heads.append(head[2])

        for col_num, head in enumerate(tbl_heads, 1):
            cell = sheet.cell(row=1, column=col_num, value=head)
            cell.font = Font(bold=True)
            cell.border = self.border

        wb.save(xl_path)
        self.utility.add_info(f'Создан: {xl_name} в директории:\n'
                              f'{path}\n'
                              f'{'-' * 90}')