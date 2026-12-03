""" -*- coding: utf-8 -*- """
""" -*- Python v.3.13 -*- """
"""by Fat Sparrow"""

import wx
import wx.lib.buttons as buttons
from os.path import join
from menu import Menu
from utility import Utility
from configs import Configs, iconPath


class UI(wx.Frame):
    def __init__(self):
        super().__init__(None, id=wx.ID_ANY, name='MainWindow', title='Overlord')
        self.xl_name = 'Поставщики ЕГРЮЛ'
        self.init_ui()
        self.init_icons()
        self.unit_utility()
        self.init_configs()
        self.init_menu()

    def init_ui(self):
        self.SetMinSize((525, 450))
        self.mainPanel = wx.Panel(self)
        self.mainSizer = wx.BoxSizer(wx.VERTICAL)
        self.mainPanel.SetSizer(self.mainSizer)

        """functional (upper) part"""
        upperPanel = wx.Panel(self.mainPanel)
        upperSizer = wx.BoxSizer(wx.HORIZONTAL)
        upperPanel.SetSizer(upperSizer)

        groupSizer = wx.BoxSizer(wx.VERTICAL)

        """Directory part"""
        dirSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.inputPath = wx.TextCtrl(upperPanel, wx.TE_PROCESS_ENTER)
        self.inputPath.SetMinSize(wx.Size(-1, 10))
        self.inputPath.SetFont(wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        self.inputPath.SetHint('Введите путь для сохранения. По умолчанию папка "Документы"')

        btnIcon = wx.Image(join(iconPath, 'folder.ico'), wx.BITMAP_TYPE_ICO)
        btnIcon = btnIcon.Scale(28, 28, wx.IMAGE_QUALITY_HIGH)
        btnBitmap = wx.Bitmap(btnIcon)
        self.btn_tree = buttons.GenBitmapButton(upperPanel, wx.ID_ANY,btnBitmap, style= wx.BORDER_NONE)
        self.btn_tree.SetMinSize((28, 28))

        dirSizer.Add(self.inputPath, 1, wx.EXPAND | wx.UP | wx.DOWN | wx.RIGHT, 3)
        dirSizer.Add(self.btn_tree, 0, wx.EXPAND | wx.LEFT, 1)

        """Buttons panel"""
        self.btnPanel = wx.Panel(upperPanel)
        btnSizer = wx.BoxSizer(wx.HORIZONTAL)
        self.btnPanel.SetSizer(btnSizer)

        self.btn_start = wx.Button(self.btnPanel, wx.ID_ANY, 'Получить данные')
        self.btn_clear = wx.Button(self.btnPanel, wx.ID_ANY, 'Очистить поле ввода')

        self.btn_excel = wx.Button(self.btnPanel, wx.ID_ANY, 'Открыть файл')
        self.btn_folder = wx.Button(self.btnPanel, wx.ID_ANY, 'Открыть папку')

        openSizer = wx.BoxSizer(wx.VERTICAL)
        openSizer.Add(self.btn_excel, 1, wx.EXPAND, 1)
        openSizer.Add(self.btn_folder, 1, wx.EXPAND, 1)

        btnSizer.Add(self.btn_start, 1, wx.EXPAND | wx.TOP, 5)
        btnSizer.Add(self.btn_clear, 1, wx.EXPAND | wx.TOP, 5)
        btnSizer.Add(openSizer,1, wx.EXPAND | wx.TOP, 5)

        """switch panel"""
        self.radioBox = wx.RadioBox(upperPanel, wx.ID_ANY,
                                    label='По завершении:',
                                    choices=['Открыть файл', 'Открыть папку', 'Ждать чуда'],
                                    majorDimension=3,
                                    style=wx.RA_SPECIFY_ROWS
                                    )
        self.radioBox.SetSelection(0)


        """info tabel (down part)"""
        self.info = wx.TextCtrl(self.mainPanel, wx.ID_ANY, name='info',
                                style=wx.TE_MULTILINE | wx.TE_RICH2,
                                value='Для получения справки нажмите F1'
                                )
        self.sb = wx.StatusBar(self.mainPanel)
        self.sb.SetStatusText('Можно начинать')


        groupSizer.Add(dirSizer, 0, wx.EXPAND | wx.ALL, 1)
        groupSizer.Add(self.btnPanel, 1, wx.EXPAND | wx.BOTTOM | wx.FIXED_MINSIZE, 0)

        upperSizer.Add(groupSizer, 1, wx.EXPAND | wx.ALL, 5)
        upperSizer.Add(self.radioBox, 0, wx.BOTTOM | wx.RIGHT, 5)

        self.mainSizer.Add(upperPanel, 0, wx.EXPAND, 0)
        self.mainSizer.Add(self.info, 1, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 6)
        self.mainSizer.Add(self.sb, 0, wx.EXPAND | wx.LEFT, 5)

    def init_icons(self):
        icons = ['overlord.ico', 'folder.ico']
        headIcon = wx.Icon(join(iconPath, icons[0]), wx.BITMAP_TYPE_ICO)
        self.SetIcon(headIcon)

    def init_menu(self):
        Menu(self, self.utility)

    def init_configs(self):
        Configs(self, self.utility)

    def unit_utility(self):
        self.utility = Utility(self)



def main():
    app = wx.App()
    frame = UI()
    frame.Show()
    app.MainLoop()

if __name__ == "__main__":
    main()
