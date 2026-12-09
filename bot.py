import telebot, sqlite3, re, random, os, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

BOT_TOKEN = os.environ.get("BOT_TOKEN", "9140347598:AAEaF_Jn5LKsi2m6fHI_oYINv3zKkk0mMDs")
bot = telebot.TeleBot(BOT_TOKEN)

conn = sqlite3.connect('bot_data.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('CREATE TABLE IF NOT EXISTS learned (question TEXT PRIMARY KEY, answer TEXT)')
conn.commit()

BAD_WORDS = [,"مادرقوه","کونی","کیر","کصکش","زن جنده","خارکصه","حرومزاده","مادرجنده","بیناموس ",]
ROASTS = ["ننت جنده است دیگه دست من که نی  {name} ","وایسا کارم با این خواهر جنده ات تموم بشه بعد باهم حرف میزنیم  {name} ","دوست ندارم چیزی بهت بگم جاش کمکت میکنم بابات رو پیدا کنی  {name} ",  من نمیفهمم اینه حرومزاده چی میگه شما میفهمید {name} "  "ای کاش بابات اون شب میخوابید","میدونی فرق تو و دارابی چیه ؟ اون ننش 24 ساعت کار میکنه تو ننت 12 ساعت "]


def is_ad(t):
    return any(re.search(p, t or '', re.I) for p in [r'https?://',r't\.me/',r'@\w+',r'joinchat'])

@bot.message_handler(func=lambda m: m.chat.type in ['group','supergroup'], content_types=['text'])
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
            q,a = parts[0].strip(), parts[1].strip()
            cursor.execute("INSERT OR REPLACE INTO learned VALUES (?,?)",(q,a))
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

    cursor.execute("SELECT answer FROM learned WHERE question=?",(text,))
    r = cursor.fetchone()
    if r:
        bot.reply_to(message, r[0])
        return

    cursor.execute("SELECT question,answer FROM learned")
    for q,a in cursor.fetchall():
        if q in text or text in q:
            bot.reply_to(message, a)
            return

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message, "📖 /learn سوال => جواب\n/forget سوال\nبه ممد بگو سلام\فحش بدی دهنت گاییدس  😏")

@bot.message_handler(commands=['forget'])
def forget(message):
    t = message.text.replace('/forget','').strip()
    cursor.execute("DELETE FROM learned WHERE question=?",(t,))
    conn.commit()
    bot.reply_to(message, f"🗑 حذف شد: {t}")

print("ربات روشن شد...")
bot.infinity_polling()
# --- وب سرور فیک برای Render ---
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
