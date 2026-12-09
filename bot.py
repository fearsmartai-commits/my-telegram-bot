import telebot, sqlite3, re, random, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9140347598:AAEaF_Jn5LKsi2m6fHI_oYINv3zKkk0mMDs")
bot = telebot.TeleBot(BOT_TOKEN)

conn = sqlite3.connect('bot_data.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('CREATE TABLE IF NOT EXISTS learned (question TEXT PRIMARY KEY, answer TEXT)')
conn.commit()

BAD_WORDS = "کیر","حرومزاده","کونی","گاله","مادرجنده","کصکش","حروم لقمه","کصکش","خارکصه ","بی‌ناموس","مادر قهوه" ]
ROASTS = ["ننه خرابته😂", "مادرجنده ", "ننت جنده است دیگه دست خودت نیست که ", "عیبی نداره جاش کمکت میکنم پدرت رو پیدا کنی ", "احمق کون","از پدرت تشکر کن بگو از زنش خیلی راضی هستن همه ", "پق پق اوه اوه میدونی صدا چیه خواهرته مشتری ها خواهرت باهم رسیدن "]

def is_ad(t):
    return any(re.search(p, t or '', re.I) for p in [r'https?://', r't\.me/', r'@\w+', r'joinchat'])

@bot.message_handler(func=lambda m: m.chat.type in ['group', 'supergroup'], content_types=['text'])
def handle(message):
    text = message.text.strip()
    chat_id = message.chat.id
    name = message.from_user.first_name or "کاربر"

    if is_ad(text):
        try:
            bot.delete_message(chat_id, message.message_id)
            bot.send_message(chat_id, f"🚫 {name}، تبلیغ ممنوع!")
        except: pass
        return

    if text.startswith('/learn'):
        parts = text.replace('/learn','').strip().split('=>')
        if len(parts)==2:
            q, a = parts[0].strip(), parts[1].strip()
            cursor.execute("INSERT OR REPLACE INTO learned VALUES (?,?)", (q, a))
            conn.commit()
            bot.reply_to(message, f"✅ یاد گرفتم: «{q}» → «{a}»")
        else:
            bot.reply_to(message, "فرمت: /learn سوال => جواب")
        return

    m = re.match(r'^به\s+(\S+)\s+بگو\s+(.+)$', text)
    if m:
        bot.send_message(chat_id, f"@{m.group(1)} 📢 {name} می‌گه: {m.group(2)}")
        return

    if any(w in text for w in BAD_WORDS):
        bot.reply_to(message, random.choice(ROASTS).format(name=name))
        return

    cursor.execute("SELECT answer FROM learned WHERE question=?", (text,))
    r = cursor.fetchone()
    if r:
        bot.reply_to(message, r[0])
        return

    cursor.execute("SELECT question,answer FROM learned")
    for q, a in cursor.fetchall():
        if q in text or text in q:
            bot.reply_to(message, a)
            return

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message, "📖 /learn سوال => جواب\n/forget سوال\nبه ممد بگو سلام\nفحش بدی دهنت گاییده است 😏")

@bot.message_handler(commands=['forget'])
def forget(message):
    t = message.text.replace('/forget','').strip()
    cursor.execute("DELETE FROM learned WHERE question=?", (t,))
    conn.commit()
    bot.reply_to(message, f"🗑️ حذف شد: {t}")

class DummyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is Running!")

def run_web():
    port = int(os.environ.get("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), DummyHandler)
    server.serve_forever()

if name == "main":
    threading.Thread(target=run_web, daemon=True).start()
    print("Bot is starting...")
    bot.infinity_polling()
