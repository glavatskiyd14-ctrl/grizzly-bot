# bot.py
import logging
import os
from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
from grizzly_api import GrizzlyAPI, GrizzlyAPIError

load_dotenv()

API_TOKEN = os.getenv("TG_BOT_TOKEN")
GRIZZLY_API_KEY = os.getenv("GRIZZLY_API_KEY")
GRIZZLY_BASE_URL = os.getenv("GRIZZLY_BASE_URL", "https://grizzlysms.com/api")

if not API_TOKEN or not GRIZZLY_API_KEY:
    raise RuntimeError("TG_BOT_TOKEN и GRIZZLY_API_KEY должны быть заданы в переменных окружения")

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)
grizzly = GrizzlyAPI(api_key=GRIZZLY_API_KEY, base_url=GRIZZLY_BASE_URL)

USERS_ORDERS = {}

kb_main = ReplyKeyboardMarkup(resize_keyboard=True)
kb_main.add(KeyboardButton("Баланс"), KeyboardButton("Купить номер"))
kb_main.add(KeyboardButton("Статус заказа"), KeyboardButton("Отменить заказ"))

@dp.message_handler(commands=["start"])
async def cmd_start(message: types.Message):
    await message.reply("Привет! Я помогу купить виртуальный номер. Выберите действие:", reply_markup=kb_main)

@dp.message_handler(lambda m: m.text == "Баланс")
async def show_balance(message: types.Message):
    try:
        bal = grizzly.get_balance()
        await message.reply(f"Баланс: {bal}")
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка при получении баланса: {e}")

@dp.message_handler(lambda m: m.text == "Купить номер")
async def buy_start(message: types.Message):
    try:
        services = grizzly.get_services()
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка при получении списка сервисов: {e}")
        return
    svc_list = services.get("services") or services
    text = "Доступные сервисы:
"
    for s in svc_list:
        sid = s.get("id") if isinstance(s, dict) else str(s)
        name = s.get("name", sid) if isinstance(s, dict) else sid
        text += f"- {sid} ({name})\n"
    text += "\nОтправьте сообщение в формате: service_id country_code"
    await message.reply(text)

@dp.message_handler(lambda m: m.text and len(m.text.split()) == 2)
async def buy_receive_choice(message: types.Message):
    service, country = message.text.split()
    await message.reply(f"Пробую купить для сервиса '{service}' в стране '{country}'...")
    try:
        order = grizzly.buy_number(service=service, country=country)
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка покупки: {e}")
        return
    user_id = message.from_user.id
    USERS_ORDERS.setdefault(user_id, []).append(order)
    await message.reply(f"Заказ создан:\n{order}")

@dp.message_handler(lambda m: m.text == "Статус заказа")
async def ask_order_status(message: types.Message):
    user_id = message.from_user.id
    orders = USERS_ORDERS.get(user_id)
    if not orders:
        await message.reply("У вас нет сохранённых заказов.")
        return
    text = "Ваши заказы (id):\n"
    for o in orders:
        oid = o.get("order_id") or o.get("id") or str(o)
        text += f"- {oid}\n"
    text += "\nОтправьте order_id чтобы получить статус."
    await message.reply(text)

@dp.message_handler(lambda m: m.text and (m.text.startswith("order_") or m.text.isdigit()))
async def get_status_by_id(message: types.Message):
    order_id = message.text.strip()
    try:
        status = grizzly.get_order_status(order_id)
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка получения статуса: {e}")
        return
    await message.reply(f"Статус заказа {order_id}:\n{status}")

@dp.message_handler(lambda m: m.text == "Отменить заказ")
async def ask_cancel(message: types.Message):
    await message.reply("Отправьте order_id для отмены. Формат: cancel <order_id>")

@dp.message_handler(lambda m: m.text and m.text.startswith("cancel "))
async def cancel_order(message: types.Message):
    parts = message.text.split(maxsplit=1)
    if len(parts) < 2:
        await message.reply("Неверный формат. Используйте: cancel <order_id>")
        return
    order_id = parts[1].strip()
    try:
        res = grizzly.cancel_order(order_id)
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка отмены: {e}")
        return
    await message.reply(f"Результат отмены: {res}")

@dp.message_handler(commands=["getsms"])
async def cmd_getsms(message: types.Message):
    parts = message.text.split()
    if len(parts) != 2:
        await message.reply("Использование: /getsms <order_id>")
        return
    order_id = parts[1]
    try:
        sms = grizzly.get_sms(order_id)
    except GrizzlyAPIError as e:
        await message.reply(f"Ошибка получения SMS: {e}")
        return
    await message.reply(f"SMS для заказа {order_id}:\n{sms}")

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
