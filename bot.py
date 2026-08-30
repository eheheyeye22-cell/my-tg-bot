import asyncio
import logging
import os
import random
from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# Токен вашего бота
TOKEN = "8890223041:AAF9MuRb8oHwbs6L4iPs5St_l4WZOK3BYM8"

logging.basicConfig(level=logging.INFO)
router = Router()


class BuyUsernameStates(StatesGroup):
    waiting_for_length = State()


def get_main_menu():
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🛒 Купить юз", callback_data="buy_username")],
            [
                InlineKeyboardButton(text="📋 Критерии", callback_data="criteria"),
                InlineKeyboardButton(
                    text="🔍 Подобрать юз", callback_data="pick_username"
                ),
            ],
            [
                InlineKeyboardButton(
                    text="💬 Поддержка", callback_data="support"
                )
            ],
        ]
    )


@router.message(CommandStart())
async def cmd_start(message: Message):
    welcome_text = (
        f"Привет, {message.from_user.first_name}!\n"
        "Добро пожаловать в нашего бота по продаже эксклюзивных юзернеймов."
    )
    await message.answer(welcome_text, reply_markup=get_main_menu())


@router.callback_query(F.data == "buy_username")
async def process_buy(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "Сколько символов должно присутствовать в юзернейме?\n"
        "Введите цифру от 5 до 20:"
    )
    await state.set_state(BuyUsernameStates.waiting_for_length)
    await callback.answer()


@router.message(BuyUsernameStates.waiting_for_length)
async def process_length_input(message: Message, state: FSMContext):
    if not message.text.isdigit():
        await message.answer("Пожалуйста, введите корректное число от 5 до 20.")
        return

    length = int(message.text)

    if not (5 <= length <= 20):
        await message.answer(
            "Число должно быть в диапазоне от 5 до 20. Попробуйте еще раз:"
        )
        return

    await state.clear()

    searching_msg = await message.answer("Ищем...")
    await asyncio.sleep(4)
    await searching_msg.delete()

    found_count = random.randint(1, 40)

    seller_keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="Связаться с продавцом",
                    url="https://t.me/YOUR_SELLER_USERNAME",
                )
            ]
        ]
    )

    await message.answer(
        f"Найдено {found_count} юзернеймов", reply_markup=seller_keyboard
    )
    await message.answer("Будем покупать?")


@router.callback_query(F.data.in_({"criteria", "pick_username", "support"}))
async def process_other_buttons(callback: CallbackQuery):
    actions = {
        "criteria": "Здесь будут указаны критерии подбора юзернеймов.",
        "pick_username": "Функция подбора юзернеймов находится в разработке.",
        "support": "Если у вас есть вопросы, напишите в поддержу: @YOUR_SUPPORT",
    }
    await callback.answer()
    await callback.message.answer(actions.get(callback.data))


async def main():
    bot = Bot(token=TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
