import os
import threading
import time

from flask import Flask
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, ContextTypes

# =========================
# الإعدادات
# =========================

BOT_TOKEN = os.getenv("BOT_TOKEN")
CHANNEL_USERNAME = "@ma3alabdy"

# =========================
# سيرفر بسيط لـ Render
# =========================

app = Flask(__name__)

@app.route("/")
def home():
    return "Bot is running!"

def run_web_server():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


# =========================
# التحقق من الاشتراك
# =========================

async def check_subscription(user_id, bot):
    try:
        member = await bot.get_chat_member(
            chat_id=CHANNEL_USERNAME,
            user_id=user_id
        )

        return member.status in ["member", "administrator", "creator"]

    except Exception as e:
        print("Subscription check error:", e)
        return False


# =========================
# أمر البداية
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user = update.effective_user

    subscribed = await check_subscription(
        user.id,
        context.bot
    )

    if not subscribed:

        keyboard = [
            [
                InlineKeyboardButton(
                    "📢 اشترك في القناة",
                    url="https://t.me/ma3alabdy"
                )
            ],
            [
                InlineKeyboardButton(
                    "✅ تحقق من الاشتراك",
                    callback_data="check_subscription"
                )
            ]
        ]

        await update.message.reply_text(
            "⚠️ يجب الاشتراك في قناتنا أولاً لاستخدام البوت.\n\n"
            "1️⃣ اضغط على زر الاشتراك\n"
            "2️⃣ اشترك في القناة\n"
            "3️⃣ اضغط على «تحقق من الاشتراك»",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return

    await update.message.reply_text(
        "✅ تم التحقق من اشتراكك.\n\n"
        "مرحباً بك في بوت الملفات 📚\n"
        "سيتم تجهيز نظام الملفات قريباً."
    )


# =========================
# تشغيل البوت
# =========================

def run_bot():

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is not set")

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(
        CommandHandler("start", start)
    )

    print("Bot started...")

    application.run_polling(
        allowed_updates=Update.ALL_TYPES
    )


# =========================
# التشغيل
# =========================

if __name__ == "__main__":

    web_thread = threading.Thread(
        target=run_web_server,
        daemon=True
    )

    web_thread.start()

    run_bot()
