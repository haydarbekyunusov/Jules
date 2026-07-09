import logging
import asyncio
import os
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from duckduckgo_search import DDGS
from litellm import acompletion
from database import init_db, get_user, add_user, update_user_setting, get_all_subscribed_users
import datetime

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# /start command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    await add_user(user_id)

    reply_keyboard = [
        ['/set_provider', '/set_model'],
        ['/set_apikey', '/daily_news'],
        ['/help']
    ]
    markup = ReplyKeyboardMarkup(reply_keyboard, resize_keyboard=True)

    await update.message.reply_text(
        "Salom! Men sizning ko'p funksiyali agentingizman (Hermes kabi).\n"
        "Siz istalgan provayder va modelni tanlashingiz, API kalitingizni kiritishingiz va savollar berishingiz mumkin.\n\n"
        "Buyruqlar:\n"
        "/set_provider <provayder_nomi> - Provayderni tanlash (masalan, openai, anthropic, gemini)\n"
        "/set_model <model_nomi> - Modelni tanlash (masalan, gpt-3.5-turbo, claude-3-opus-20240229)\n"
        "/set_apikey <api_kalit> - API kalitni kiritish\n"
        "/daily_news - Har kuni so'nggi modellar va provayderlar haqida ma'lumot olishni yoqish/o'chirish\n"
        "Shunchaki savol yozing va men javob beraman!",
        reply_markup=markup
    )

async def set_provider(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Iltimos, provayder nomini kiriting: /set_provider <provayder_nomi>")
        return
    provider = context.args[0].lower()
    await update_user_setting(user_id, 'provider', provider)
    await update.message.reply_text(f"Provayder '{provider}' ga o'zgartirildi.")

async def set_model(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Iltimos, model nomini kiriting: /set_model <model_nomi>")
        return
    model = context.args[0]
    await update_user_setting(user_id, 'model', model)
    await update.message.reply_text(f"Model '{model}' ga o'zgartirildi.")

async def set_apikey(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Iltimos, API kalitini kiriting: /set_apikey <api_kalit>\nDiqqat: Xavfsizlik uchun kalitni faqat shu yerga kiriting.")
        return
    api_key = context.args[0]
    await update_user_setting(user_id, 'api_key', api_key)
    # Xabarni o'chirib tashlash yaxshi amaliyot, lekin oddiylik uchun saqlab qolamiz.
    await update.message.reply_text("API kalitingiz muvaffaqiyatli saqlandi!")

async def toggle_daily_news(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user = await get_user(user_id)
    if user:
        current_status = user[3]
        new_status = not current_status
        await update_user_setting(user_id, 'subscribed_daily', new_status)
        status_text = "yoqildi" if new_status else "o'chirildi"
        await update.message.reply_text(f"Kunlik AI yangiliklari {status_text}.")
    else:
        await update.message.reply_text("Foydalanuvchi topilmadi. Iltimos /start tugmasini bosing.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    user_text = update.message.text

    # Ignore commands
    if user_text.startswith('/'):
        return

    user = await get_user(user_id)
    if not user:
        await update.message.reply_text("Iltimos, avval /start ni bosing.")
        return

    provider, model, api_key, _ = user

    if not api_key:
        await update.message.reply_text("Siz API kalitni kiritmadingiz. Iltimos, /set_apikey yordamida kiriting.")
        return

    await update.message.reply_chat_action(action="typing")

    try:
        # LiteLLM format: "provider/model" if provider is specified, or just "model" for openai
        model_name = f"{provider}/{model}" if provider != 'openai' else model

        response = await acompletion(
            model=model_name,
            messages=[{"role": "user", "content": user_text}],
            api_key=api_key
        )
        answer = response.choices[0].message.content
        await update.message.reply_text(answer)
    except Exception as e:
        logger.error(f"Error during API call: {e}")
        await update.message.reply_text(f"Xatolik yuz berdi. Provayder, model yoki API kalitni tekshiring.\nBatafsil: {str(e)}")

# Daily task
async def send_daily_news(context: ContextTypes.DEFAULT_TYPE):
    logger.info("Sending daily news...")
    try:
        users = await get_all_subscribed_users()
        if not users:
            return

        # DDGS synchronous calls block event loop, running in thread
        def get_news():
            with DDGS() as ddgs:
                return list(ddgs.text("latest AI models open source providers free limits api", max_results=3))

        results = await asyncio.to_thread(get_news)

        news_message = "Bugungi so'nggi AI yangiliklari va provayder ma'lumotlari:\n\n"
        for res in results:
            news_message += f"🔹 {res['title']}\n{res['body']}\n{res['href']}\n\n"

        for (user_id,) in users:
            try:
                await context.bot.send_message(chat_id=user_id, text=news_message)
            except Exception as e:
                logger.error(f"Failed to send to {user_id}: {e}")
    except Exception as e:
        logger.error(f"Error in daily news task: {e}")

async def post_init(application: Application) -> None:
    # Initialize DB in the same event loop as the application
    await init_db()

def main():
    # .env fayldan yoki argumentdan bot tokenni olish
    bot_token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not bot_token:
        print("TELEGRAM_BOT_TOKEN environment o'zgaruvchisi topilmadi!")
        return

    application = Application.builder().token(bot_token).post_init(post_init).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(CommandHandler("set_provider", set_provider))
    application.add_handler(CommandHandler("set_model", set_model))
    application.add_handler(CommandHandler("set_apikey", set_apikey))
    application.add_handler(CommandHandler("daily_news", toggle_daily_news))

    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Scheduler within python-telegram-bot
    job_queue = application.job_queue
    # Har kuni UTC bo'yicha 9:00 da (masalan, Toshkent vaqti bilan 14:00)
    time_to_run = datetime.time(hour=9, minute=0, tzinfo=datetime.timezone.utc)
    job_queue.run_daily(send_daily_news, time=time_to_run)

    # Start bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == '__main__':
    main()
