import wx
import string
import threading
from os import startfile
from os.path import exists, join
from api import API
from tree import TreeFrame
from excel import Excel
from configs import default_dir, RGB, BLACK_LIST_PATH

class Utility:
    def __init__(self, parent):
        self.click = True
        self.tree_frame = None
        self.sanitizing = False
        self.session_inn = []
        self.prnt = parent
        self.info_ = self.prnt.info
        self.init_api()
        self.init_excel()
        self.init_binds()

    def open_tree(self, event):
        if not self.tree_frame:
            self.path = self.prnt.inputPath.GetValue()
        self.sb_set(0, 'Выберите путь к файлу и укажите его название')
        if self.tree_frame:
            try:
                self.prnt.inputPath.SetValue(self.path)

                self.sb_set('b', 'Выбор отменен')
                self.tree_frame.Close()
                return
            except RuntimeError:
                self.tree_frame = None

        self.tree_frame = TreeFrame(self.prnt)
        self.tree_frame.Show()
        event.Skip()

    def open_xl(self, event):
        self.prnt.mainPanel.Disable()
        path = self.prnt.inputPath.GetValue()
        xl_name = self.prnt.xl_name + '.xlsx'
        xl_path = join(path, xl_name)
        if self.click:
            self.prnt.info.SetValue('')
            self.click = False
        if exists(path):
            try:
                if self.excel.excel_open_check(xl_path, xl_name):
                    startfile(xl_path)
                    self.add_info(f'Открыт файл {xl_path}')
                    self.sb_set('g', f'Открыт файл {xl_path}')
            except Exception as e:
                self.add_info(e)
                self.sb_set('r', f'Файл не найден {xl_path}')

        elif not path:
            try:
                xl_path = join(default_dir, xl_name)
                startfile(xl_path)
                self.add_info(f'Открыт файл {xl_path}')
                self.sb_set('g', f'Открыт файл {xl_path}')
            except Exception as e:
                self.add_info(e)
                self.sb_set('r', f'Файл не найден {xl_path}')
        else:
            self.add_info(f'Указанный путь не найден {path}')
            self.sb_set('r', f'Указанный путь не найден {path}')
        self.prnt.mainPanel.Enable()
        if event:
            event.Skip()

    def open_folder(self, event):
        path = self.prnt.inputPath.GetValue()
        if self.click:
            self.prnt.info.SetValue('')
            self.click = False
        if exists(path):
            try:
                startfile(path)
                self.add_info(f'Открыта папка: {path}')
                self.sb_set('g', f'Открыта папка: {path}')
            except Exception as e:
                self.add_info(e)
        elif path == '':
            startfile(default_dir)
            self.add_info(f'Открыта папка по умолчанию: {default_dir}')
            self.sb_set('g', f'Открыта папка по умолчанию: {default_dir}')
        else:
            self.add_info(f'Указанный путь не найден {path}')
            self.sb_set('r', f'Указанный путь не найден {path}')
        if event:
            event.Skip()

    def cleanAll(self, event):
        self.click = False
        self.set_info('Введите ИНН/ОГРН:')
        self.sb_set(0, 'Введите ИНН/ОГРН')
        if event:
            event.Skip()

    def start_request(self, event):
        self.click = False
        self.prnt.mainPanel.Disable()
        inns = self.text_checker()
        if not inns:
            self.prnt.mainPanel.Enable()
        else:
            thread = threading.Thread(target=self.api_req, args=(inns,))
            thread.daemon = True
            thread.start()

        event.Skip()

    def api_req(self, inns):
        inn_list = self.api.inn_requests(inns)
        rb_pos = self.prnt.radioBox.GetSelection()
        if inn_list:
            self.excel.agent_to_excel(inn_list)
        if rb_pos == 0:
            self.open_xl(None)
        elif rb_pos == 1:
            self.open_folder(None)


        wx.CallAfter(self.prnt.mainPanel.Enable)

    def text_checker(self):
        _inn_list = []
        income_text = (self.prnt.info.GetValue()
                       .replace(',', ' ')
                       .replace('.', ' ')
                       .replace("'", ' ')
                       .replace('"', ' ')
                       .replace(':', ' ')
                       .replace(';', ' ')
                       .replace('/', ' ')
                       .strip().split())

        for i in income_text:
            if len(i) in [10, 12, 13] and i.isdigit():
                _inn_list.append(i)
        _inn_list = set(_inn_list)

        checked_list = list(set(self.session_inn) & _inn_list)
        inn_list = list(_inn_list - set(self.session_inn))
        len_inn_list = len(inn_list)
        len_checked_list = len(checked_list)
        if len_inn_list > 0:
            self.add_info('')
            self.add_info('-'*90)
            self.add_info(f'Найдены {len_inn_list} ИНН/ОГРН для запроса:\n{'\n'.join(inn_list)}')
        else:
            self.add_info('-' * 90)
            self.add_info('* * * Не найдено ИНН/ОГРН для запроса! * * *')
            self.sb_set('y', 'Не найдено ИНН/ОГРН для запроса')
            return None

        if len_checked_list > 0:
            self.add_info(f'{len_checked_list} ИНН/ОГРН уже проверены в эту сессию:\n{'\n'.join(checked_list)}')
        return inn_list

    def path_checker(self,event):
        path = self.prnt.inputPath.GetValue()
        if exists(path):
            self.sb_set(0, 'Путь: ОК')
            self.prnt.btnPanel.Enable()
        elif not path:
            self.sb_set(0, 'В ожидании чуда')
            self.prnt.btnPanel.Enable()
        else:
            self.sb_set('r', 'Путь: не найден')
            self.prnt.btnPanel.Disable()
        if event:
            event.Skip()

    def set_info(self, msg):
        self.prnt.info.SetValue(f'{msg}\n')
        self.prnt.info.SetInsertionPointEnd()
        self.prnt.info.SetFocus()

    def add_info(self, msg):
        self.prnt.info.AppendText(f'{msg}\n')
        self.prnt.info.SetInsertionPointEnd()
        self.prnt.info.SetFocus()

    def sb_set(self, color, msg):
        if not color:
            self.prnt.sb.SetBackgroundColour(wx.NullColour)
        else:
            self.prnt.sb.SetBackgroundColour(wx.Colour(RGB[color]))
        if msg:
            self.prnt.sb.SetStatusText(msg)
        self.prnt.sb.Refresh()

    def first_click(self, event):
        if self.click:
            self.click = False
            self.cleanAll(event)
        event.Skip()

    def init_api(self):
        self.api = API(self)

    def init_excel(self):
        self.excel = Excel(self)

    def init_binds(self):
        self.prnt.btn_tree.Bind(wx.EVT_BUTTON, self.open_tree)
        self.prnt.btn_start.Bind(wx.EVT_BUTTON, self.start_request)
        self.prnt.btn_clear.Bind(wx.EVT_BUTTON, self.cleanAll)
        self.prnt.btn_excel.Bind(wx.EVT_BUTTON, self.open_xl)
        self.prnt.btn_folder.Bind(wx.EVT_BUTTON, self.open_folder)

        self.prnt.info.Bind(wx.EVT_LEFT_DOWN, self.first_click)
        self.prnt.inputPath.Bind(wx.EVT_TEXT, self.path_checker)

        self.prnt.inputPath.Bind(wx.EVT_CHAR, self.symbol_checker0)
        self.prnt.inputPath.Bind(wx.EVT_TEXT, self.symbol_past_checker)

    def symbol_checker0(self, event):
        key_code = event.GetKeyCode()
        if key_code < 32 or key_code > 256 or key_code == 127:
            event.Skip()
            return

        key = chr(key_code)
        insert_pos = self.prnt.inputPath.GetInsertionPoint()
        txt = self.prnt.inputPath.GetValue()
        if insert_pos == 0:
            if key in string.ascii_letters or key == '\\':
                event.Skip()
                return
            else:
                self.sb_set('r', 'Только латинское обозначение дисков: C, D, E и т.п.')
                return
        elif insert_pos == 1 and txt[0] in string.ascii_letters:
            if key == ':':
                event.Skip()
                return
            else:
                self.sb_set('r', 'Только ":"')
                return
        elif insert_pos == 2 and txt[0] in string.ascii_letters and txt[1] == ':':
            if key == '\\':
                event.Skip()
                return
            else:
                self.sb_set('r', 'Только "\\"')
                return
        else:
            if key in BLACK_LIST_PATH or key == ':':
                self.sb_set('r', f'Недопустимый символ: {key}')
                return
            self.prnt.inputPath.SetInsertionPoint(insert_pos)
            event.Skip()

    def symbol_past_checker(self, event):
        if self.sanitizing:
            event.Skip()
            return
        widget = event.GetEventObject()
        txt = widget.GetValue()
        clean_txt = ''.join(i for i in txt if i not in BLACK_LIST_PATH)

        if clean_txt != txt:
            self.sanitizing = True
            try:
                widget.SetValue(clean_txt)
                widget.SetInsertionPointEnd()
            finally:
                self.sanitizing = False
        event.Skip()