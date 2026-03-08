import aiogram
from routers import root_router

bot = aiogram.Bot('8579045352:AAHmkuslwAP62EY8HfMkPZ-bcNxX1b1kFKs')
dp = aiogram.Dispatcher()

dp.include_router(root_router)