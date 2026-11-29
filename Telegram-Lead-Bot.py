import asyncio
import logging
from aiogram import Bot, Dispatcher, F, types
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

# Вставьте сюда свой токен от @BotFather для теста (перед загрузкой на GitHub удалите его!)
BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
ADMIN_ID = 123456789  # Вставьте свой Telegram ID (узнать можно в боте @userinfobot)

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Состояния для пошагового опроса клиента
class OrderForm(StatesGroup):
    name = State()
    contact = State()
    task = State()

# Клавиатура главного меню
main_kb = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📝 Оставить заявку")]],
    resize_keyboard=True
)

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        "Привет! Я бот для приёма заявок.\nНажмите кнопку ниже, чтобы оформить запрос:",
        reply_markup=main_kb
    )

@dp.message(F.text == "📝 Оставить заявку")
async def start_order(message: types.Message, state: FSMContext):
    await state.set_state(OrderForm.name)
    await message.answer("Как вас зовут?", reply_markup=types.ReplyKeyboardRemove())

@dp.message(OrderForm.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(OrderForm.contact)
    await message.answer("Оставьте ваш контакт для связи (телефон или @username):")

@dp.message(OrderForm.contact)
async def process_contact(message: types.Message, state: FSMContext):
    await state.update_data(contact=message.text)
    await state.set_state(OrderForm.task)
    await message.answer("Кратко опишите вашу задачу:")

@dp.message(OrderForm.task)
async def process_task(message: types.Message, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    # Формируем текст заявки для админа
    lead_text = (
        f"🔥 **Новая заявка!**\n\n"
        f"👤 **Имя:** {data['name']}\n"
        f"📞 **Контакт:** {data['contact']}\n"
        f"📋 **Задача:** {message.text}\n"
        f"🔗 **Профиль:** @{message.from_user.username or 'скрыт'}"
    )

    # Отправляем заявку администратору
    try:
        await bot.send_message(ADMIN_ID, lead_text, parse_mode="Markdown")
    except Exception as e:
        logging.error(f"Не удалось отправить заявку админу: {e}")

    await message.answer("✅ Спасибо! Ваша заявка принята, скоро мы с вами свяжемся.", reply_markup=main_kb)

async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
