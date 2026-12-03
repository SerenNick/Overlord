import wx
import sys
import configparser
from os import getenv, environ, makedirs
from os.path import join, dirname, abspath, exists

user = getenv("USERPROFILE")

appData_path = join(environ.get("APPDATA"), 'Overlord')
userDoc_path = join(user, 'Documents', 'Overlord')
default_dir = join(user, 'Documents')
default_xl_name = 'Поставщики ЕГРЮЛ'

config_dirs = [appData_path, userDoc_path]
config_name = 'config.ini'

configs = configparser.ConfigParser()
BLACK_LIST_PATH = ['|', '/', '*', '?', '<', '>', '"']
BLACK_LIST_NAME = ['|', '/', '*', '?', '<', '>', '"', ':', '\\']
KEYS = [[1, 'n', 'Полное наименование'],
        [2, 'c', 'Сокращенное наименование'],
        [3, 'i', 'ИНН'],
        [4, 'p', 'КПП'],
        [5, 'e', 'Дата прекращения'],
        [6, 'rn','Населенный пункт'],
        [7, 'g', 'ЕИО'],
        [8, 'v', 'Рег.недействительна'],
        # [9, 'o', 'ОГРН'],
        # [10, 'r', 'Дата присвоения ОГРН'],
        # [11, 'k', 'Форма']
        ]
permission = ['Мне сюда нельзя. Сорян((',
              'Это папка 18+, сюда без сопровождения низя.',
              'Я еще не дорос до посещения этой директории',
              'Я бы мог рассказать, что тут, но мне самому не говорят',
              'Не прошли фейс-контроль',
              'Простите! Четвертое измерение безвременно не доступно, разворачиваемся',
              'Смелость города берет, но для посещения этой директории одной смелости не достаточно',
              'Если раньше вам сюда было можно, то сейчас не можно',
              'Баба Маша с метлой дальше не пускает'
              ]
RGB = {'g' : (200, 255, 200), # green
       'y' : (255, 255, 150), # yellow
       'o' : (255, 200,  50), # orange
       'r' : (255, 175, 175), # red
       'b' : (161, 219, 240)  # blue
       }

class Configs:
    def __init__(self, parent, utility):
        self.prnt = parent
        self.utility = utility
        self.config_load()
        self.prnt.Bind(wx.EVT_CLOSE, self.config_save)

    def config_save(self, event):
        pos_x, pos_y = self.prnt.GetPosition()
        win_w, win_h = self.prnt.GetSize()
        path = self.prnt.inputPath.GetValue()
        if not path:
            path = default_dir
        rb_select = self.prnt.radioBox.GetSelection()
        xl_name = self.prnt.xl_name
        if not xl_name:
            xl_name = default_xl_name

        configs['Window'] = {'pos_x': pos_x,
                             'pos_y': pos_y,
                             'win_w': win_w,
                             'win_h': win_h
                              }

        configs['Settings'] = {'path_to_file' : path,
                               'rb'   : rb_select,
                               'file' : xl_name
                               }

        _dir_ = self.config_dir_checker()
        if not _dir_:
            print('not saved')
        else:
            try:
                configPath = join(_dir_, config_name)
                with open(configPath, 'w', encoding='utf-8') as f:
                    configs.write(f)

            except Exception as e:
                print('config writing error: ', e)
                pass

        event.Skip()

    def config_dir_checker(self):
        for dir_ in config_dirs:
            if not exists(dir_):
                try:
                    makedirs(dir_)
                    return dir_
                except Exception as e:
                    print(e)
                    pass
            else:
                return dir_

    def config_load(self):
        self.prnt.SetMaxSize((900,900))
        dir_ = self.config_dir_checker()
        config_path = join(dir_, config_name)
        configs.read(config_path, encoding='utf-8')

        if 'Window' in configs:
            config = configs['Window']
            pos_x = int(config.get('pos_x', 100))
            pos_y = int(config.get('pos_y', 100))
            win_w = int(config.get('win_w', 525))
            win_h = int(config.get('win_h', 600))

            self.prnt.SetPosition((pos_x, pos_y))
            self.prnt.SetSize((win_w, win_h))

        if 'Settings' in configs:
            config = configs['Settings']
            rb = int(config.get('rb', 0))
            path = str(config.get('path_to_file', default_dir))
            xl_name = str(config.get('file', default_xl_name))

            self.prnt.inputPath.SetValue(path)
            self.prnt.radioBox.SetSelection(rb)
            if not xl_name:
                self.prnt.xl_name = default_xl_name


def appPATH():
    if hasattr(sys, "frozen"):
        return dirname(sys.executable)
    else:
        return dirname(abspath(__file__))

def iconPATH():
    return join(appPATH(), 'icons')

appPath = appPATH()
iconPath = iconPATH()

# строка 109 добавить try/except