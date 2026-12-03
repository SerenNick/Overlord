import wx
from os.path import join
from configs import default_xl_name, iconPath, BLACK_LIST_NAME

class TreeFrame(wx.Frame):
    def __init__(self, parent):
        self.sanitizing = False
        self.prnt = parent
        self.path = self.prnt.inputPath.GetValue()
        pos_x, pos_y = self.prnt.GetPosition()
        win_w, win_h = self.prnt.GetSize()
        w_pos_x = pos_x + win_w - 15

        super().__init__(parent,
                         title='Выбор директории',
                         size=(300, win_h),
                         pos=(w_pos_x, pos_y),
                         style=wx.DEFAULT_FRAME_STYLE | wx.FRAME_FLOAT_ON_PARENT)
        self.tree_ui()
        self.init_icons()
        self.binds()


    def tree_ui(self):
        panel = wx.Panel(self)
        sizer = wx.BoxSizer(wx.VERTICAL)
        panel.SetSizer(sizer)

        self.treeCtrl = wx.GenericDirCtrl(panel, style=wx.DIRCTRL_DIR_ONLY)
        self.tree = self.treeCtrl.GetTreeCtrl()
        sizer.Add(self.treeCtrl, 1, wx.EXPAND | wx.ALL, 5)

        self.input_xl_name = wx.TextCtrl(panel, style=wx.TE_PROCESS_ENTER)
        self.input_xl_name.SetHint('Файл по умолчанию: Поставщики ЕГРЮЛ')
        self.input_xl_name.SetValue(self.prnt.xl_name)
        sizer.Add(self.input_xl_name, 0, wx.EXPAND | wx.ALL, 5)

        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.btn_ok = wx.Button(panel, wx.ID_ANY, 'OK')
        self.btn_cancel = wx.Button(panel, wx.ID_ANY, 'Отмена')
        btn_sizer.Add(self.btn_ok, 1, wx.EXPAND | wx.ALL, 0)
        btn_sizer.Add(self.btn_cancel, 1, wx.EXPAND | wx.ALL, 0)

        sizer.Add(btn_sizer, 0, wx.EXPAND | wx.ALL, 5)

    def init_icons(self):
        icons = ['overlord.ico', 'folder.ico']
        headIcon = wx.Icon(join(iconPath, icons[0]), wx.BITMAP_TYPE_ICO)
        self.SetIcon(headIcon)

    def leftClick(self, event):
        pos = event.GetPosition()
        item, flags = self.tree.HitTest(pos)
        if flags & wx.TREE_HITTEST_ONITEMBUTTON:
            event.Skip()
            return
        if item and item.IsOk():

            if self.tree.IsExpanded(item):
                self.tree.Collapse(item)
            else:
                self.tree.Expand(item)
        else:
            event.Skip()
            return

        path = self.treeCtrl.GetPath(item)
        self.prnt.inputPath.SetValue(path)

        # event.Skip()

    def binds(self):
        self.Bind(wx.EVT_CHAR_HOOK, self.on_char_hook)
        self.tree.Bind(wx.EVT_LEFT_DOWN, self.leftClick)
        self.btn_ok.Bind(wx.EVT_BUTTON, self.on_ok_btn)
        self.btn_cancel.Bind(wx.EVT_BUTTON, self.on_cancel_btn)
        self.input_xl_name.Bind(wx.EVT_CHAR, self.symbol_checker)
        self.input_xl_name.Bind(wx.EVT_TEXT, self.symbol_past_checker)

    def symbol_checker(self, event):
        key = chr(event.GetKeyCode())
        if key in BLACK_LIST_NAME:
            self.prnt.utility.sb_set('r', f'Недопустимый символ: {key}')
            return

        event.Skip()

    def symbol_past_checker(self, event):
        if self.sanitizing:
            event.Skip()
            return
        widget = event.GetEventObject()
        txt = widget.GetValue()
        clean_txt = ''.join(i for i in txt if i not in BLACK_LIST_NAME)

        if clean_txt != txt:
            self.sanitizing = True
            try:
                widget.SetValue(clean_txt)
                widget.SetInsertionPointEnd()
            finally:
                self.sanitizing = False
        event.Skip()



    def on_ok_btn(self, event):
        get_name = self.input_xl_name.GetValue()
        get_name = ' '.join(get_name.split())
        if not get_name:
            get_name = default_xl_name
            self.prnt.utility.add_info(f'Установлено имя файла по умолчанию: {default_xl_name}')
        else:
            self.prnt.utility.add_info(f'Установлено имя файла: {get_name}')

        self.prnt.xl_name = get_name
        self.prnt.utility.sb_set('g', 'Выбор сохранен')
        self.Close()
        event.Skip()

    def on_cancel_btn(self, event):
        self.prnt.inputPath.SetValue(self.path)
        self.prnt.utility.sb_set('b', 'Выбор отменен')
        self.Close()
        event.Skip()

    def on_char_hook(self, event):
        if event.GetKeyCode() in (wx.WXK_NUMPAD_ENTER,wx.WXK_RETURN):
            self.on_ok_btn(event)
        elif event.GetKeyCode() in (wx.WXK_ESCAPE, wx.WXK_F8):
            self.on_cancel_btn(event)
        else:
            event.Skip()
