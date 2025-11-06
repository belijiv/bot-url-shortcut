import asyncio

from aiogram import Bot, Dispatcher, Router, F
from aiogram.types import Message
from aiogram.filters import Command
import requests

from settings import settings

bot = Bot(token=settings['TOKEN'])
dp = Dispatcher()
router = Router()
dp.include_router(router)

bitly_key = settings['BITLY_API_KEY']

allowed_users = settings['ALLOWED_USERS']

def shorten_url(long_url: str) -> str:
    url = "https://api-ssl.bitly.com/v4/shorten"
    headers = {
        "Authorization": f"Bearer {bitly_key}",
        "Content-Type": "application/json"
    }
    data = {"long_url": long_url}

    response = requests.post(url, headers=headers, json=data)
    if response.status_code in [200, 201]:
        return response.json()["link"]
    else:
        raise Exception(f"Ошибка: {response.status_code} - {response.text}")


@router.message(Command('start'))
async def start_handler(msg: Message):
    if msg.from_user.id in allowed_users:
        await msg.answer("Привет! Отправь мне ссылку для сокращения!")
    else:
        await msg.answer("У вас нет доступа к этому боту.")


@router.message(F.text)
async def url_handler(msg: Message):
    if msg.from_user.id in allowed_users:
        try:
            print(f"Получена ссылка: {msg.text}")
            short_url = shorten_url(msg.text)
            await msg.answer(f"Сокращенная ссылка:\n{short_url}")
        except Exception as e:
            print(f"Ошибка: {e}")
            await msg.answer("Произошла ошибка. Проверьте ссылку и попробуйте снова.")
    else:
        await msg.answer("У вас нет доступа к этому боту.")


async def main():
    print('Бот запущен!')
    await dp.start_polling(bot)


if __name__ == '__main__':
    asyncio.run(main())
