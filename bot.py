import os
import telebot
from datetime import datetime
import urllib.parse

# ТОКЕНЫ ИЗ RENDER (БЕЗОПАСНО!)
BOT_TOKEN = os.getenv('BOT_TOKEN')
YOUR_TELEGRAM_ID = int(os.getenv('YOUR_TELEGRAM_ID', '1660657556'))
SHEET_ID = os.getenv('SHEET_ID')
CREDS_JSON = os.getenv('CREDS_JSON')

bot = telebot.TeleBot(BOT_TOKEN)
user_sources = {}

@bot.message_handler(commands=['start'])
def start(message):
    source = "органика"
    if len(message.text.split()) > 1:
        source = message.text.split()[1]
    user_sources[message.chat.id] = source
    bot.send_message(message.chat.id, f"✅ Источник: {source}\n\n☕ Добро пожаловать!\n/survey")

@bot.message_handler(commands=['survey'])
def survey(message):
    bot.send_message(message.chat.id, "🎉 Анкета работает!\nВопрос 1/11: Как вас зовут?")

print("🚀 Бот запущен на Render!")
bot.polling(none_stop=True)
