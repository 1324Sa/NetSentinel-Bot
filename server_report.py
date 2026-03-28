import telebot
import psutil
import mysql.connector
import socket
import csv
import os
import requests
from datetime import datetime
import time
from colorama import Fore, Style, init

# 1. تهيئة الألوان والبيانات الأساسية
init(autoreset=True)

# --- إعداداتك الخاصة (يجب تعبئتها) ---
TOKEN = "معلوماتك"
CHAT_ID = "معلوماتك" # رقم الآيدي الخاص بك فقط
DB_PASS = "معلوماتك"
BASE_IP = "معلوماتك"  # نطاق الشبكة المحلية الخاص بك

bot = telebot.TeleBot(TOKEN)
last_seen_details = {}

# --- دالة جلب معلومات السيرفرات الخارجية ---
def get_mysql_banner(ip):
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.8)
            s.connect((ip, 3306))
            banner = s.recv(1024)
            if banner:
                return banner[5:20].decode('utf-8', errors='ignore').strip()
    except:
        return "Protected/Hidden"
    return "N/A"

# --- دالة الحماية (Security Filter) ---
def is_authorized(message):
    return str(message.chat.id) == str(CHAT_ID)

# ==========================================
# الأوامر التفاعلية (Telegram Commands)
# ==========================================

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    if not is_authorized(message):
        bot.reply_to(message, "❌ الوصول مرفوض! هذا النظام خاص.")
        return
        
    welcome_text = (
        "🔐 *نظام التحكم الأمني جاهز*\n\n"
        "📊 `/status` - حالة الجهاز (القرص والرام)\n"
        "🔍 `/scan` - فحص الشبكة عن MySQL وتجلب الـ Banner\n"
        "💾 `/db` - حجم قاعدة البيانات المحلية\n"
        "📜 `/log` - آخر 5 عمليات مسجلة في CSV"
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(commands=['status'])
def check_status(message):
    if is_authorized(message):
        disk = psutil.disk_usage('/').percent
        ram = psutil.virtual_memory().percent
        cpu = psutil.cpu_percent()
        res = (f"🖥️ *تقرير الحالة الحالي:*\n"
               f"- استهلاك القرص: `{disk}%`\n"
               f"- استهلاك الرام: `{ram}%`\n"
               f"- استهلاك المعالج: `{cpu}%`")
        bot.reply_to(message, res, parse_mode="Markdown")
    else:
        bot.reply_to(message, "❌ غير مسموح لك بالوصول!")

@bot.message_handler(commands=['scan'])
def network_scan(message):
    if not is_authorized(message): return
    
    bot.send_message(message.chat.id, "🔍 جاري الفحص العميق للشبكة... انتظر.")
    found = []
    for i in range(1, 21): # فحص أول 20 IP للسرعة
        ip = f"{BASE_IP}{i}"
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.1)
            if s.connect_ex((ip, 3306)) == 0:
                version = get_mysql_banner(ip)
                found.append(f"🌐 `{ip}` - Info: `{version}`")
    
    response = "*نتائج فحص الشبكة:*\n" + "\n".join(found) if found else "❌ لم يتم العثور على أجهزة."
    bot.send_message(message.chat.id, response, parse_mode="Markdown")

@bot.message_handler(commands=['db'])
def db_stats(message):
    if not is_authorized(message): return
    try:
        conn = mysql.connector.connect(host="localhost", user="root", password=DB_PASS)
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(data_length + index_length) / 1024 / 1024 FROM information_schema.TABLES")
        size = float(cursor.fetchone()[0] or 0.0)
        bot.reply_to(message, f"💾 *حجم البيانات:* `{size:.2f} MB`", parse_mode="Markdown")
        conn.close()
    except Exception as e:
        bot.reply_to(message, f"❌ خطأ في القاعدة: {e}")

# ==========================================
# تشغيل البوت والرسائل الترحيبية
# ==========================================

if __name__ == "__main__":
    print(f"{Fore.GREEN}{Style.BRIGHT}==========================================")
    print(f"{Fore.GREEN}🚀 Server Security Bot is now ACTIVE in VS Code")
    print(f"{Fore.GREEN}📡 Authorized Admin ID: {CHAT_ID}")
    print(f"{Fore.GREEN}==========================================")
    
    try:
        # إرسال رسالة ترحيبية عند تشغيل الكود في VS Code
        bot.send_message(CHAT_ID, "🚀 *نظام المراقبة متصل الآن عبر VS Code*\nأرسل `/help` لرؤية الأوامر.", parse_mode="Markdown")
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"{Fore.RED}❌ Connection Error: {e}")
        time.sleep(5)