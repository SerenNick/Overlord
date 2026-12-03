import wx
from help import show_help

class Menu:
    def __init__(self, parent, utility):
        self.prnt = parent
        self.utility = utility
        self.init_menu()
        self.init_accelerators()

    def init_menu(self):
        menu_bar = wx.MenuBar()
        menu_main = wx.Menu()

        """Hot keys sub menu"""
        keys_menu = wx.Menu()
        self.key_start = wx.MenuItem(keys_menu, wx.ID_ANY, 'Получить данные\tCtrl+Enter')
        self.key_clean = wx.MenuItem(keys_menu, wx.ID_ANY, 'Стереть все\tCtrl+D')  # +F5
        self.key_open_file = wx.MenuItem(keys_menu, wx.ID_ANY, 'Открыть файл\tF6')
        self.key_open_folder = wx.MenuItem(keys_menu, wx.ID_ANY, 'Открыть папку\tF7')
        self.key_selection = wx.MenuItem(keys_menu, wx.ID_ANY, 'Отк | Не отк\t''F11, F12')

        keys_menu.Append(self.key_start)
        keys_menu.Append(self.key_clean)
        keys_menu.Append(self.key_selection)
        keys_menu.Append(self.key_open_file)
        keys_menu.Append(self.key_open_folder)

        menu_main.Append(wx.ID_ANY, 'Быстрые клавиши', keys_menu)

        key_help = wx.MenuItem(menu_main, wx.ID_ANY, 'Помощь\tF1')
        key_exit = wx.MenuItem(keys_menu, wx.ID_ANY, 'Выход\tCtrl+W')
        menu_main.Append(key_help)
        menu_main.Append(key_exit)
        menu_bar.Append(menu_main, 'Меню')

        self.prnt.SetMenuBar(menu_bar)


        self.prnt.Bind(wx.EVT_MENU, self.hot_exit, key_exit)
        self.prnt.Bind(wx.EVT_MENU, self.utility.open_xl,     self.key_open_file)
        self.prnt.Bind(wx.EVT_MENU, self.utility.cleanAll,    self.key_clean)
        self.prnt.Bind(wx.EVT_MENU, self.utility.open_folder, self.key_open_folder)
        self.prnt.Bind(wx.EVT_MENU, self.utility.start_request, self.key_start)
        self.prnt.Bind(wx.EVT_MENU, self.open_help, key_help)

    def radioSwitcher(self, event, forward):
        pos = self.prnt.radioBox.GetSelection()
        if forward:
            set_pos = (pos + 1) % 3
        else:
            set_pos = (pos - 1) % 3
        self.prnt.radioBox.SetSelection(set_pos)


    def init_accelerators(self):
        id_start, id_exit, id_tree, id_clean, id_xl, id_folder, id_rbDown, id_rbUp, id_help = wx.NewIdRef(9)

        accelerators = [
            (wx.ACCEL_NORMAL, wx.WXK_F4, id_start),
            (wx.ACCEL_NORMAL, wx.WXK_F5, id_clean),
            (wx.ACCEL_NORMAL, wx.WXK_F6, id_xl),
            (wx.ACCEL_NORMAL, wx.WXK_F7, id_folder),
            (wx.ACCEL_NORMAL, wx.WXK_F8, id_tree),
            (wx.ACCEL_NORMAL, wx.WXK_F11, id_rbDown),
            (wx.ACCEL_NORMAL, wx.WXK_F12, id_rbUp),
            (wx.ACCEL_NORMAL, wx.WXK_F1, id_help)
        ]

        self.prnt.Bind(wx.EVT_MENU, self.utility.start_request, id_start)
        self.prnt.Bind(wx.EVT_MENU, self.utility.open_xl, id_xl)
        self.prnt.Bind(wx.EVT_MENU, self.utility.open_folder, id_folder)
        self.prnt.Bind(wx.EVT_MENU, self.utility.cleanAll, id_clean)
        self.prnt.Bind(wx.EVT_MENU, self.utility.open_tree, id_tree)
        self.prnt.Bind(wx.EVT_MENU, self.open_help, id_help)
        self.prnt.Bind(wx.EVT_MENU, lambda e: self.radioSwitcher(e, forward=False), id_rbDown)
        self.prnt.Bind(wx.EVT_MENU, lambda e: self.radioSwitcher(e, forward=True), id_rbUp)
        self.prnt.SetAcceleratorTable(wx.AcceleratorTable(accelerators))

    def hot_exit(self, event):
        self.prnt.Close()
        event.Skip()

    def open_help(self, event):
        show_help(self.prnt)
        if event:
            event.Skip()