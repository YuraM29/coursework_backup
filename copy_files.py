import requests
from bs4 import BeautifulSoup

YA_API_URL = "https://cloud-api.yandex.net/v1/disk/resources"
YA_UPLOAD_URL = "https://cloud-api.yandex.net/v1/disk/resources/upload"
folder_name = "PY-144"

def listproxy():
    url = 'https://proxymania.su/free-proxy?type=&speed=1000'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 OPR/127.0.0.0'
    }
    response = requests.get(url, headers=headers)
    if response.status_code != 200:
        print(f"Ошибка загрузки страницы ({response.status_code}). Возможно, сайт временно недоступен.")
        return []

    soup = BeautifulSoup(response.text, 'html.parser')
    table = soup.find('table')

    if table is None:
        print("Таблицы с прокси не найдено.")
        return []

    rows = table.find_all('tr')[1:]  # пропускаем первую строку-заголовок
    list_proxy = []

    for row in rows:
        columns = row.find_all('td')
        if len(columns) > 0:
            ip = columns[0].text.strip()  # IP
            list_proxy.append(f"{ip}")  # Создаём список прокси.

    return list_proxy

def testproxy():

    base_url = f"https://cataas.com/cat/says/low"
    proxies_list = listproxy()

    for proxy in proxies_list:
        proxies = {
            'https': proxy
        }
        try:
            response = requests.get(base_url, proxies=proxies, timeout=5)
            if response.status_code == 200:
                print(f"Рабочий прокси: {proxy}")
                return proxy  # Возвращаем рабочий прокси
            else:
                print(f"Ошибка при скачивании через прокси {proxy}, код ответа: {response.status_code}")
        except requests.RequestException as e:
            print(f"Ошибка при доступе через прокси {proxy}: {e}")

    print("Не удалось найти рабочий прокси.")
    return None

def create_folder(ya_token):

    headers = {
        'Authorization': f'OAuth {ya_token}'
    }
    params = {
        'path': folder_name
    }
    response = requests.put(YA_API_URL, headers=headers, params=params)
    if response.status_code == 201:
        print(f"Папка {folder_name} успешно создана.")
    elif response.status_code == 409:
        print(f"Папка {folder_name} уже существует.")
    else:
        print(f"Ошибка при создании папки {folder_name}, код ответа: {response.status_code}")

def copyfiles(image_texts, ya_token):
    headers = {
        'Authorization': f'OAuth {ya_token}'
    }

    working_proxy = testproxy()
    if working_proxy is None:
        print("Не удалось найти рабочий прокси для загрузки изображений.")
        return

    create_folder(ya_token)

    for text in image_texts:
        image_url = f"https://cataas.com/cat/says/{text}"
        filename = f"{text}.jpg"

        proxies = {
            'https': working_proxy
        }
        try:
            image_response = requests.get(image_url, proxies=proxies, stream=True)
            if image_response.status_code != 200:
                print(f"Ошибка при загрузке изображения {text}, код ответа: {image_response.status_code}")
                continue

            params = {
                'path': f"{folder_name}/{filename}",
                'overwrite': 'true'
            }
            response = requests.get(YA_UPLOAD_URL, headers=headers, params=params)
            if response.status_code != 200:
                print(f"Ошибка при получении ссылки для загрузки файла {filename}, код ответа: {response.status_code}")
                continue

            # Отправляем изображение на Яндекс.Диск
            upload_url = response.json().get('href')
            upload_response = requests.put(upload_url, data=image_response.content)
            if upload_response.status_code == 201:
                print(f"Файл {filename} успешно загружен на Яндекс.Диск.")
            else:
                print(f"Ошибка при загрузке файла {filename}, код ответа: {upload_response.status_code}")
        except requests.RequestException as e:
            print(f"Ошибка при доступе через прокси {working_proxy}: {e}")

def main():
    print("Введите токен Яндекс.Диска:")
    ya_token = input().strip()
    if len(ya_token) > 0:
        print("Токен успешно введен.")
    else:
        print("Вы ничего не ввели. Повторите попытку.")
        return

    image_texts = []
    counter = 1
    while True:
        text = input(f"Введите текст для картинки. \nПо окончании ввода введите Stop или оставьте пустую строку и нажмите Enter \n{counter}: ").strip()
        if text.lower() == "stop" or text.lower() == "":
            break
        image_texts.append(text)
        counter += 1

    if image_texts:
        copyfiles(image_texts, ya_token)
    else:
        print("Не введены тексты для картинок.")

if __name__ == "__main__":
    main()