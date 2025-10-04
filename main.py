
import requests
import time
import threading
from flask import Flask

AVITO_CLIENT_ID = '12mLjX0hAVBMxAnieKHH'
AVITO_CLIENT_SECRET = '616t8gSsm8odXj-lkVVqNAQdh6Oo6ms-OSOB4v8z'

TELEGRAM_BOT_TOKEN = '8339113185:AAHR_8DALrAXaFB8bstARYY16z2pfF-MP80'
TELEGRAM_CHAT_ID = '639306010'

POLL_INTERVAL = 30

def send_telegram_message(text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    data = {'chat_id': TELEGRAM_CHAT_ID, 'text': text}
    response = requests.post(url, data=data)
    if response.status_code != 200:
        print(f"Ошибка отправки в Telegram: {response.text}")

def get_access_token():
    url = 'https://api.avito.ru/token/'
    data = {
        'grant_type': 'client_credentials',
        'client_id': AVITO_CLIENT_ID,
        'client_secret': AVITO_CLIENT_SECRET
    }
    response = requests.post(url, data=data)
    response.raise_for_status()
    return response.json()['access_token']

def get_messages(access_token):
    url = 'https://api.avito.ru/core/v1/messages'
    headers = {'Authorization': f'Bearer {access_token}'}
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.json()

def bot_loop():
    last_message_ids = set()
    access_token = get_access_token()

    send_telegram_message("✅ Бот запущен и ждёт новых сообщений с Авито")

    while True:
        try:
            messages_data = get_messages(access_token)
            print("Получены сообщения:", messages_data)

            messages = messages_data.get('messages', [])
            if not messages:
                send_telegram_message("⚠️ Нет новых сообщений. Возможно, API ничего не вернул.")
            for thread in messages:
                msg_id = thread['id']
                if msg_id not in last_message_ids:
                    last_message_ids.add(msg_id)
                    text = f"Новое сообщение от {thread['user']['name']}:\n{thread['last_message']['text']}"
                    send_telegram_message(text)

            time.sleep(POLL_INTERVAL)
        except Exception as e:
            print(f"Ошибка: {e}")
            try:
                access_token = get_access_token()
            except:
                pass
            time.sleep(10)

app = Flask(__name__)

@app.route('/')
def index():
    return 'Бот работает!'

if __name__ == '__main__':
    threading.Thread(target=bot_loop, daemon=True).start()
    app.run(host='0.0.0.0', port=10000)
