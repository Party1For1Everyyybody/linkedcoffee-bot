# Установка библиотек
import os
os.system("pip install pyTelegramBotAPI gspread google-auth google-auth-oauthlib google-auth-httplib2 oauth2client")

import telebot
from datetime import datetime
import urllib.parse
import gspread
from google.oauth2.service_account import Credentials
import json

# ============================================
# 🔥 НАСТРОЙКИ (ЗАМЕНИТЕ НА СВОИ)
# ============================================
BOT_TOKEN = "8568277527:AAGlvDCRzGm9jk8LR_3Bk7Z5jaax-9pnGcA"
YOUR_TELEGRAM_ID = 1660657556

# Google Sheets (получите JSON на console.cloud.google.com)
CREDS_JSON = '''{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "your-key-id", 
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "your-service@project.iam.gserviceaccount.com",
  "client_id": "123456789",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
  "client_x509_cert_url": ""
}'''

SHEET_ID = "1ABC123def456ghi789jkl0MNO"  # ID вашей Google Таблицы

SCOPE = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive"
]

# Глобальное хранилище источников
user_sources = {}

# ============================================
# GOOGLE SHEETS ФУНКЦИИ
# ============================================
def save_user_source(chat_id, source, name="не заполнено"):
    try:
        creds = Credentials.from_service_account_info(json.loads(CREDS_JSON), scopes=SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SHEET_ID).worksheet("Источники")
        row = [datetime.now().strftime('%d.%m.%Y %H:%M'), chat_id, source, name, f"@{bot.get_chat(chat_id).username}"]
        sheet.append_row(row)
    except:
        pass

def save_profile_to_sheets(name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for, linkedin, subscription, username, source):
    try:
        creds = Credentials.from_service_account_info(json.loads(CREDS_JSON), scopes=SCOPE)
        client = gspread.authorize(creds)
        sheet = client.open_by_key(SHEET_ID).sheet1  # Основная вкладка "Лист1"
        row = [
            datetime.now().strftime('%d.%m.%Y %H:%M'),
            name, biz_center, floor, job, lunch, spot, expertise, goal, 
            looking_for, linkedin, subscription, username, source
        ]
        sheet.append_row(row)
    except Exception as e:
        print(f"Ошибка Sheets: {e}")

bot = telebot.TeleBot(BOT_TOKEN)

# ============================================
# 🎯 КОМАНДА СТАРТ (с UTM отслеживанием)
# ============================================
@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    
    # Извлекаем источник из команды (/start yandex)
    source = "органика"
    text_parts = message.text.split()
    if len(text_parts) > 1:
        source = text_parts[1]
    
    user_sources[chat_id] = source
    save_user_source(chat_id, source)
    
    bot.send_message(
        message.chat.id,
        "☕ Добро пожаловать в LinkedCoffee!\n\n"
        "Мы помогаем знакомиться с коллегами в вашем бизнес-центре.\n"
        "Напишите /survey — и ответьте на 10 вопросов."
    )

# ============================================
# 📊 СТАТИСТИКА (только для вас)
# ============================================
@bot.message_handler(commands=['stats'])
def stats_command(message):
    if message.chat.id != YOUR_TELEGRAM_ID:
        return
    
    source_stats = {}
    for chat_id, source in user_sources.items():
        source_stats[source] = source_stats.get(source, 0) + 1
    
    stats_text = "📊 СТАТИСТИКА ИСТОЧНИКОВ (текущая сессия):\n\n"
    for source, count in source_stats.items():
        stats_text += f"• {source}: {count} чел.\n"
    stats_text += f"\nВсего: {len(user_sources)} пользователей"
    
    bot.send_message(message.chat.id, stats_text)

# ============================================
# 📝 АНКЕТА (10 вопросов + подписка)
# ============================================
@bot.message_handler(commands=['survey'])
def survey(message):
    msg = bot.send_message(message.chat.id, "Вопрос 1/11\nКак вас зовут?")
    bot.register_next_step_handler(msg, get_name)

def get_name(message):
    name = message.text
    bot.send_message(message.chat.id, f"Приятно познакомиться, {name}!")
    msg = bot.send_message(message.chat.id, "Вопрос 2/11\nВ каком бизнес-центре вы работаете?")
    bot.register_next_step_handler(msg, get_biz_center, name)

def get_biz_center(message, name):
    biz_center = message.text
    msg = bot.send_message(message.chat.id, "Вопрос 3/11\nКакой этаж / башня / крыло?\n(Можно пропустить — отправьте «пропустить»)") 
    bot.register_next_step_handler(msg, get_floor, name, biz_center)

def get_floor(message, name, biz_center):
    floor = message.text
    msg = bot.send_message(message.chat.id, "Вопрос 4/11\nГде вы работаете и кем?\n(Компания + должность / своё дело / фриланс)")
    bot.register_next_step_handler(msg, get_job, name, biz_center, floor)

def get_job(message, name, biz_center, floor):
    job = message.text
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("🕛 12:00–13:00", "🕐 13:00–14:00")
    markup.row("🕑 14:00–15:00", "🎯 Гибкий / плавающий")
    msg = bot.send_message(message.chat.id, "Вопрос 5/11\nВаш обычный обеденный перерыв?", reply_markup=markup)
    bot.register_next_step_handler(msg, get_lunch, name, biz_center, floor, job)

def get_lunch(message, name, biz_center, floor, job):
    lunch = message.text
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("☕ Кофейня в лобби", "🥗 Столовая / фуд-корт")
    markup.row("🏢 Коворкинг / лаунж-зона", "🚬 На улице у входа")
    markup.row("🚶‍♂️ Гуляю по району")
    msg = bot.send_message(message.chat.id, "Вопрос 6/11\nГде вас можно встретить днём?", reply_markup=markup)
    bot.register_next_step_handler(msg, get_spot, name, biz_center, floor, job, lunch)

def get_spot(message, name, biz_center, floor, job, lunch):
    spot = message.text
    bot.send_message(message.chat.id, "✅ Клавиатура убрана", reply_markup=telebot.types.ReplyKeyboardRemove())
    msg = bot.send_message(message.chat.id, "Вопрос 7/11\nЧем вы занимаетесь профессионально?\n(Кратко: сфера, роль, экспертиза)")
    bot.register_next_step_handler(msg, get_expertise, name, biz_center, floor, job, lunch, spot)

def get_expertise(message, name, biz_center, floor, job, lunch, spot):
    expertise = message.text
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("🤝 Обмен опытом", "💡 Идеи / партнёрства")
    markup.row("🧠 Ищу ментора", "👋 Приятные знакомства")
    msg = bot.send_message(message.chat.id, "Вопрос 8/11\nС какой целью знакомитесь с соседями?", reply_markup=markup)
    bot.register_next_step_handler(msg, get_goal, name, biz_center, floor, job, lunch, spot, expertise)

def get_goal(message, name, biz_center, floor, job, lunch, spot, expertise):
    goal = message.text
    bot.send_message(message.chat.id, "✅ Клавиатура убрана", reply_markup=telebot.types.ReplyKeyboardRemove())
    msg = bot.send_message(message.chat.id, "Вопрос 9/11\nКого хотите встретить?\n(Профессия, сфера, интересы — или напишите «любой»)") 
    bot.register_next_step_handler(msg, get_looking_for, name, biz_center, floor, job, lunch, spot, expertise, goal)

def get_looking_for(message, name, biz_center, floor, job, lunch, spot, expertise, goal):
    looking_for = message.text
    msg = bot.send_message(message.chat.id, "Вопрос 10/11\nВаш LinkedIn (ссылка или username)")
    bot.register_next_step_handler(msg, get_linkedin, name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for)

def get_linkedin(message, name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for):
    linkedin = message.text
    
    markup = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.row("✅ Да", "❌ Нет")
    msg = bot.send_message(
        message.chat.id,
        "🔥 Хотите оставить заявку на безлимитную подписку мэтчей?\n"
        "💎 Для тех, кто уже оставил заявку — всего 399₽ вместо 500₽!\n\n"
        "Выберите:",
        reply_markup=markup
    )
    bot.register_next_step_handler(msg, get_subscription, name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for, linkedin)

# ============================================
# ✅ ФИНАЛ - СОХРАНЕНИЕ В GOOGLE SHEETS + TELEGRAPH
# ============================================
def get_subscription(message, name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for, linkedin):
    subscription = message.text
    if "да" in subscription.lower():
        subscription = "✅ Да (399₽)"
    else:
        subscription = "❌ Нет"
    
    username = f"@{message.from_user.username}"
    source = user_sources.get(message.chat.id, "органика")
    
    # 1. СОХРАНЯЕМ В GOOGLE SHEETS
    save_profile_to_sheets(name, biz_center, floor, job, lunch, spot, expertise, goal, looking_for, linkedin, subscription, username, source)
    
    # 2. TELEGRAPH ССЫЛКА ДЛЯ ВАС
    profile_text = f"""
📋 НОВАЯ АНКЕТА LINKEDCOFFEE
⏰ {datetime.now().strftime('%d.%m.%Y %H:%M')}

👤 Имя: {name}
🏢 Бизнес-центр: {biz_center}
📍 Этаж/крыло: {floor}
💼 Работа: {job}
🍽 Обед: {lunch}
📍 Где бывает: {spot}
🧠 Экспертиза: {expertise}
🎯 Цель: {goal}
🔍 Ищет: {looking_for}
🔗 LinkedIn: {linkedin}
💎 Подписка: {subscription}
📱 Telegram: {username}
🔗 Источник: {source}
"""
    
    text_encoded = urllib.parse.quote(profile_text)
    telegraph_link = f"https://telegra.ph/Анкета-{datetime.now().strftime('%d%m%Y%H%M%S')}?plain={text_encoded}"
    
    bot.send_message(YOUR_TELEGRAM_ID, f"📥 Новая анкета от {username}!\n\n{telegraph_link}")
    
    # 3. ФИНАЛЬНОЕ СООБЩЕНИЕ ПОЛЬЗОВАТЕЛЮ
    bot.send_message(message.chat.id, "✅ Клавиатура убрана", reply_markup=telebot.types.ReplyKeyboardRemove())
    bot.send_message(message.chat.id, f"🌟 Вы первый из бизнес-центра «{biz_center}»!\nСтаньте первооткрывателем — пригласите коллег! 🤝")
    
    final_msg = "🎉 Анкета полностью сохранена!\n\n"
    if "Да" in subscription:
        final_msg += "💎 Ваша заявка на подписку принята! Скоро свяжемся для оплаты 399₽.\n\n"
    final_msg += """LinkedCoffee будет искать вам мэтчи среди коллег.
Как только найдём — сразу напишем!

👇 Поделитесь ботом:
https://t.me/LinkedCoffeeBot"""
    
    bot.send_message(message.chat.id, final_msg)

# ============================================
# 🚀 ЗАПУСК
# ============================================
print("🚀 LinkedCoffee БОТ ЗАПУЩЕН в Google Colab!")
print("📊 Команды: /stats (статистика источников)")
print("📱 Ссылки для рекламы:")
print("   Яндекс: https://t.me/LinkedCoffeeBot?start=yandex")
print("   VK: https://t.me/LinkedCoffeeBot?start=vk")
print("⚠️ НЕ ЗАКРЫВАЙТЕ вкладку Colab!")

bot.polling(none_stop=True)
