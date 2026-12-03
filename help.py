""" -*- coding: utf-8 -*- """
""" -*- Python v.3.13 -*- """
"""help.py — окно справки для Overlord"""

import wx
from os.path import join
from configs import iconPath, KEYS

key_results = '\n'.join(f'{key[0]}. {key[2]}' for key in KEYS)
HELP_SECTIONS = [
    ("Назначение программы",
     "Overlord получает сведения об агентах (ЮЛ и ИП) с портала ФНС "
     "egrul.nalog.ru по списку ИНН/ОГРН и сохраняет их в Excel-файл. "
     ),

    ("Порядок работы",
     "1.  Укажите путь к файлу сохранения и его имя - по умолчанию: папка - Документы, имя - Поставщики ЕГРЮЛ\n"
     "1.1 Путь к файлу - введите, вставьте или выберите с помощью дерева директорий (кнопка с иконкой папки / F8).\n"
     "1.2 Имя файла - вводится в окне древо директорий (кнопка с иконкой папки / F8)\n"
     "1.3 Обязательно нажать ОК для сохранения\n"
     "2.  Введите ИНН/ОГРН в поле информации — по одному в строке или через разделители (запятая, точка, пробел, ; : / кавычки).\n"
     "3.  Выберите действие «По завершении»: открыть файл, открыть папку или ничего не делать.\n"
     "4.  Нажмите «Получить данные» (Ctrl+Enter / F4)."),

    ("Ввод ИНН/ОГРН",
     "Принимаются номера длиной 10, 12 или 13 цифр. Дубликаты удаляются "
     "автоматически."),

    ("Выбор директории и имени файла (значок папка / F8)",
     "В окне выбора: клик по папке раскрывает/сворачивает её и подставляет путь;\n"
     "Поле внизу дочернего окна «Название файла» задаёт имя Excel-файла. OK / Enter — подтвердить, Отмена / Esc / F8 — отменить."),

    ("Работа с Excel-файлом",
     "Файл создаётся автоматически (если в указанном месте нет файла с таким названием) "
     "с заголовками столбцов. Новые строки выделяются розовым.\n"
     "При отсутствии прав предлагается папка «Документы»."),

    (f'Информация и порядок ее вывода',
     f'{key_results}'),

    ("Горячие клавиши",
     "F1 — эта справка\n"
     "F4 / Ctrl+Enter — Получить данные\n"
     "F5 / Ctrl+D — Стереть всё\n"
     "F6 — Открыть файл\n"
     "F7 — Открыть папку\n"
     "F8 — Открыть/закрыть выбор директории\n"
     "F11 / F12 — переключить «По завершении» назад/вперёд\n"
     "Ctrl+W — Выход"),

    ("Настройки",
     "При закрытии сохраняются: положение и размер окна, последний путь, "
     "вариант «По завершении», имя файла. Хранятся в config.ini в "
     "%APPDATA%\\Overlord (или Documents\\Overlord)."),

]


class HelpFrame(wx.Frame):
    """Немодальное окно справки. Один экземпляр на всё приложение."""

    _instance = None

    def __new__(cls, *args, **kwargs):
        # Синглтон: повторный F1 не плодит окна, а поднимает существующее.
        if cls._instance is not None:
            try:
                if cls._instance:
                    cls._instance.Raise()
                    cls._instance.SetFocus()
                    return cls._instance
            except RuntimeError:
                # окно уже уничтожено — создаём заново
                cls._instance = None
        return super().__new__(cls)

    def __init__(self, parent):
        if getattr(self, "_initialized", False):
            return
        self._initialized = True
        self.prnt = parent

        pos_x, pos_y = parent.GetPosition()
        win_w, _ = parent.GetSize()
        super().__init__(
            parent,
            title='Справка — Overlord',
            size=(620, 560),
            pos=(pos_x + win_w // 2 - 310, pos_y + 40),
            style=wx.DEFAULT_FRAME_STYLE | wx.FRAME_FLOAT_ON_PARENT,
        )
        HelpFrame._instance = self

        self.init_ui()
        self.init_icons()
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)
        self.Bind(wx.EVT_CLOSE, self.on_close)

    # ------------------------------------------------------------------ UI
    def init_ui(self):
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        panel.SetSizer(sizer)

        # Заголовок
        title = wx.StaticText(panel, label='Руководство пользователя')
        title_font = title.GetFont()
        title_font.SetPointSize(title_font.GetPointSize() + 4)
        title_font.SetWeight(wx.FONTWEIGHT_BOLD)
        title.SetFont(title_font)
        sizer.Add(title, 0, wx.ALL, 10)

        # Прокручиваемая область с секциями
        self.scrolled = wx.ScrolledWindow(panel, style=wx.VSCROLL)
        self.scrolled.SetScrollRate(0, 12)
        inner = wx.BoxSizer(wx.VERTICAL)
        self.scrolled.SetSizer(inner)

        for head, body in HELP_SECTIONS:
            inner.Add(self._section(head, body), 0, wx.EXPAND | wx.ALL, 6)

        sizer.Add(self.scrolled, 1, wx.EXPAND | wx.LEFT | wx.RIGHT, 6)

        # Нижняя панель с кнопкой «Закрыть»
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        btn_sizer.AddStretchSpacer()
        self.btn_close = wx.Button(panel, wx.ID_ANY, 'Закрыть')
        btn_sizer.Add(self.btn_close, 0, wx.ALL, 8)
        sizer.Add(btn_sizer, 0, wx.EXPAND)

        self.btn_close.Bind(wx.EVT_BUTTON, self.on_close)

    def _section(self, head, body):
        """Панель одной секции: жирный заголовок + текст."""
        box = wx.StaticBoxSizer(wx.VERTICAL, self.scrolled, head)
        txt = wx.StaticText(self.scrolled, label=body)
        txt.Wrap(560)
        box.Add(txt, 0, wx.EXPAND | wx.ALL, 6)
        return box

    def init_icons(self):
        try:
            head_icon = wx.Icon(join(iconPath, 'overlord.ico'), wx.BITMAP_TYPE_ICO)
            self.SetIcon(head_icon)
        except Exception:
            pass

    # -------------------------------------------------------------- события
    def on_char_hook(self, event):
        # Esc и F1 закрывают окно справки
        if event.GetKeyCode() in (wx.WXK_ESCAPE, wx.WXK_F1):
            self.on_close(event)
        else:
            event.Skip()

    def on_close(self, event):
        HelpFrame._instance = None
        self.Destroy()
        if event:
            event.Skip()


def show_help(parent):
    """Точка входа: вызывается из меню и по F1."""
    frame = HelpFrame(parent)
    frame.Show()
    frame.Raise()
    return frame