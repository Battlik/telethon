import asyncio
import sqlite3
from telethon import TelegramClient, events
from telethon.tl.functions.messages import ImportChatInviteRequest
from telethon.errors.rpcerrorlist import UserAlreadyParticipantError
import sys
from multiprocessing import freeze_support

if sys.platform.startswith('win'):
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Вставьте сюда свои данные, полученные на https://my.telegram.org
api_id = 123  # Замените на ваш api_id (целое число)
api_hash = ''  # Замените на ваш api_hash (строка)

# Имя файла сессии, можно выбрать любое
session_name = 'test'

# URL приглашения в приватный канал (каналы, доступные только по ссылке)
invite_link = "https://t.me/"

def extract_invite_hash(link: str) -> str:
    """
    Извлекает hash приглашения из ссылки.
    Предполагается, что ссылка имеет формат: https://t.me/+<invite_hash>
    """
    if '+' in link:
        return link.split('+')[-1]
    return link.rsplit('/', 1)[-1]

invite_hash = extract_invite_hash(invite_link)

# Создаем экземпляр клиента
client = TelegramClient(session_name, api_id, api_hash)

async def join_private_channel():
    """
    Присоединяется к приватному каналу по invite_hash.
    Если бот уже является участником, ищется канал среди диалогов по его названию.
    Возвращает объект канала или None, если произошла ошибка.
    """
    try:
        print("Пытаюсь присоединиться к приватному каналу...")
        result = await client(ImportChatInviteRequest(invite_hash))
        channel = result.chats[0]
        print("Успешно присоединился к каналу:", channel.title)
        return channel
    except UserAlreadyParticipantError:
        print("Бот уже является участником канала. Ищу его среди диалогов...")
        try:
            dialogs = await client.get_dialogs()
            # Замените "햪혦游봃" на точное название канала, как оно отображается в Telegram
            for dialog in dialogs:
                if dialog.name == "Подработки ДОП Перерывы (только клиентские чаты L1)":
                    print("Найден канал:", dialog.name)
                    return dialog.entity
            print("Канал с именем '햪혦游봃' не найден среди диалогов.")
            return None
        except Exception as e:
            print("Ошибка при поиске канала в диалогах:", e)
            return None
    except sqlite3.OperationalError as e:
        print("Ошибка SQLite (база сессии заблокирована):", e)
        return None
    except Exception as e:
        print("Ошибка при присоединении к каналу:", e)
        return None

async def new_message_handler(event):
    """
    Обработчик новых сообщений из канала.
    Отправляет комментарий под новым постом.
    """
    print("Получен новый пост:")
    print("ID:", event.message.id)
    print("Текст:", event.message.message)
    try:
        # Отправляем комментарий под постом.
        # Данный функционал работает, если канал имеет привязанную группу обсуждений.
        await client.send_message(
            event.chat,
            "Ваш комментарий под постом",
            comment_to=event.message.id
        )
        print(f"Комментарий отправлен под постом с id: {event.message.id}")
    except Exception as e:
        print("Ошибка при отправке комментария:", e)

async def main():
    print("Запуск клиента и авторизация...")
    await client.start()
    print("Клиент авторизован!")

    # Присоединяемся к приватному каналу
    channel = await join_private_channel()
    if channel is None:
        print("Не удалось присоединиться к приватному каналу или получить его данные.")
        return

    print("Бот присоединился к каналу:", channel.title)
    # Регистрируем обработчик событий только для сообщений из данного канала
    client.add_event_handler(new_message_handler, events.NewMessage(chats=channel.id))

    print("Бот запущен и ожидает новых сообщений в канале...")
    await client.run_until_disconnected()

if __name__ == '__main__':
    freeze_support()
    client.loop.run_until_complete(main())
    try:
        client.loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("Программа остановлена пользователем. Отключаю клиента...")
        client.loop.run_until_complete(client.disconnect())