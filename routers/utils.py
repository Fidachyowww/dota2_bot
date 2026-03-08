from aiogram import Router
from aiogram import types


utils_router = Router()


@utils_router.message()
async def handle_start(message: types.Message):
    await message.reply(
        f"<b></b>Використай команду /match.",
        parse_mode="HTML"
    )