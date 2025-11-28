import asyncio
from telethon import TelegramClient, events
from telethon.tl.functions.channels import JoinChannelRequest

# Вставьте сюда свои данные, полученные на https://my.telegram.org
api_id = 123  # Замените на ваш api_id (целое число)
api_hash = ''  # Замените на ваш api_hash (строка)

# Имя файла сессии, можно выбрать любое
session_name = 'test'

# Укажите username, id или ссылку на чат/канал, где нужно отслеживать новые посты
target_chat = '@'  # Например, '@mychannel' или числовой ID

# Создаем единственный экземпляр клиента
client = TelegramClient(session_name, api_id, api_hash)

# Обработчик для команд, начинающихся с /start
@client.on(events.NewMessage(pattern='/start'))
async def command_start_handler(event):
    await event.respond('Привет! Я бот, созданный с помощью Telethon.')

# Обработчик для новых сообщений (постов) в указанном канале
@client.on(events.NewMessage(chats=target_chat))
async def new_post_handler(event):
    print("Получен новый пост:")
    print("ID:", event.message.id)
    print("Текст:", event.message.message)
    try:
        await client.send_message(
            target_chat,
            "Ваш комментарий под постом",
            comment_to=event.message.id  # Комментарий привязывается к ID поста
        )
        print(f"Комментарий отправлен под постом с id: {event.message.id}")
    except Exception as e:
        print("Ошибка при отправке комментария:", e)

async def main():
    print("Запуск клиента и авторизация...")
    await client.start()
    print("Клиент авторизован!")

    # Пробуем присоединиться к каналу, чтобы гарантировать получение обновлений
    try:
        await client(JoinChannelRequest(target_chat))
        print(f"Присоединился к каналу {target_chat}")
    except Exception as e:
        print(f"Ошибка при присоединении к каналу {target_chat}: {e}")

    print("Бот запущен и ожидает новых сообщений и постов...")
    # Клиент будет работать до принудительной остановки
    await client.run_until_disconnected()

if __name__ == '__main__':
    client.loop.run_until_complete(main())
