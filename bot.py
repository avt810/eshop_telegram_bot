import telebot
from config import TOKEN
from database import init_db
from handler.admin import register_admin_handler
from handler.user import register_user_handler
from handler.event import send_event_handler

bot = telebot.TeleBot(TOKEN)

init_db()

register_admin_handler(bot)
register_user_handler(bot)
send_event_handler(bot)

bot.infinity_polling()

