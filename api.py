import wx
import time
import random
import requests
from configs import KEYS

len_KEYS = len(KEYS)

HEADERS = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Content-Type': 'application/x-www-form-urlencoded',
            'Origin': 'https://egrul.nalog.ru',
            'Referer': 'https://egrul.nalog.ru/',
            'Sec-Ch-Ua': '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin'
        }

class API:
    def __init__(self, utility):
        super(API, self).__init__()
        self.utility = utility

    def inn_requests(self, inn_list):
        url = 'https://egrul.nalog.ru/'
        num = len(inn_list)
        counter = 0
        sleep = 1
        filed_inn = []
        received_data = []

        self.utility.add_info('-'*90 + '\nВыполняется запрос на портал "egrul.nalog.ru"...')
        try:
            session = requests.Session()
            session.headers.update(HEADERS)

            while len(inn_list) > 0:
                for inn in inn_list:
                    counter += 1
                    percent = counter / num * 100
                    self.utility.sb_set(0, f'Запрос {counter} из {num} ({percent:.2f}%)')

                    request = {'query' : inn,}
                    response1 = session.post(url, data=request, timeout=(10, 30))
                    if response1.status_code == 500:
                        self.utility.info_.SetDefaultStyle(wx.TextAttr(wx.RED))
                        self.utility.add_info('-'*90)
                        self.utility.add_info('* * * СБОЙ В РАБОТЕ СЕРВЕРА * * *')
                        self.utility.add_info('-'*90)
                        self.utility.sb_set('r', '* * * СБОЙ В РАБОТЕ СЕРВЕРА * * *')
                        self.utility.info_.SetDefaultStyle(wx.TextAttr())
                        time.sleep(3)
                        return
                    elif response1.status_code != 200 or 't' not in response1.json():
                        counter -=1
                        sleep += 1
                        self.utility.add_info(
                            f'\n***Неудачный запрос для ИНН {inn}: Сервер Налог.ру капризничает. Возобновление работы через {sleep} c.')
                        self.sleeper(sleep)
                        continue

                    _url = response1.json()['t']
                    time_stamp = time.time() * 1000
                    url_result = f'https://egrul.nalog.ru/search-result/{_url}?r={time_stamp}&_={time_stamp}'
                    response2 = session.get(url_result, timeout=(10, 30))

                    data = response2.json()['rows']
                    if len(data) == 1:

                        if data[0].get('c') and not data[0].get('e'):
                            inn_list.remove(inn)
                            for key in KEYS:
                                received_data.append(data[0].get(key[1], ''))
                            self.utility.add_info(f'{counter}. ИНН: {inn} ({data[0].get('c')}) - сведения получены')

                        elif data[0].get('n') and not data[0].get('e'):
                            inn_list.remove(inn)
                            for key in KEYS:
                                received_data.append(data[0].get(key[1], ''))
                            self.utility.add_info(f'{counter}. ИНН: {inn} ({data[0].get('n')}) - сведения получены')

                        else:
                            inn_list.remove(inn)
                            for key in KEYS:
                                received_data.append(data[0].get(key[1], ''))
                            self.utility.add_info(f'{counter}. Агент с ИНН {inn} прекратил деятельность {data[0].get('e')}')

                    elif len(data) > 1:
                        exist = False
                        inn_list.remove(inn)
                        for row in data:
                            if row.get('n') and not row.get('e'):
                                exist = True
                                for key in KEYS:
                                    received_data.append(row.get(key[1], ''))
                                self.utility.add_info(f'{counter}. ИНН: {inn} ({row.get('n')}) - сведения получены')
                                break
                            elif row.get('e'):
                                #     exist = False
                                # if not exist:
                                self.utility.add_info(f'{counter}. ИНН: {inn} ({row.get('n')} - прекратил деятельность ({row.get('e')}')

                    else:
                        inn_list.remove(inn)
                        self.utility.add_info(f'{counter} Агента с ИНН {inn} не найден')
                    self.utility.session_inn.append(inn)
                    sleep = 1
                    time.sleep(random.uniform(0.5, 1.0))
            session.close()

        except Exception as e:
            self.utility.add_info(f'api wtf: {e}')
            self.utility.add_info(f'Не обработанные ИНН/ОГРН: {inn_list}')
            print('api wtf: ', e)

        return self.formated_data(received_data)

    def formated_data(self, data):
        if data:
            for i in range(len(data)):
                if data[i].isdigit():
                    data[i] = int(data[i])
            data = [data[i: i + len_KEYS] for i in range(0, len(data), len_KEYS)]
            return data
        else:
            self.utility.add_info('Нет данных для внесения')
            self.utility.sb_set('y', 'Нет данных для внесения')

    def sleeper(self, timeOut):
        for i in range(timeOut, 0, -1):
            self.utility.sb_set('y', f'Капризы сервера. Приостановка запросов. Возобновление через {i} с')
            wx.Yield()
            time.sleep(1)