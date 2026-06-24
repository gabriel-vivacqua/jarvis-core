import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters
from core.brain import think
from interfaces.voice import transcribe_audio

logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
ALLOWED_USER_ID = int(os.getenv("TELEGRAM_ALLOWED_USER_ID", "0"))


def _is_allowed(update: Update) -> bool:
    return update.effective_user and update.effective_user.id == ALLOWED_USER_ID


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update):
        return
    await context.bot.send_chat_action(update.effective_chat.id, "typing")
    user_id = str(update.effective_user.id)
    reply = think(user_id, update.message.text, via_voice=False)
    await update.message.reply_text(reply)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not _is_allowed(update):
        return
    await context.bot.send_chat_action(update.effective_chat.id, "typing")
    user_id = str(update.effective_user.id)

    file = await update.message.voice.get_file()
    audio_bytes = await file.download_as_bytearray()
    text = transcribe_audio(bytes(audio_bytes))

    if not text:
        await update.message.reply_text("Não consegui transcrever o áudio.")
        return

    reply = think(user_id, text, via_voice=True)
    await update.message.reply_text(reply)


def build_app():
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    app.add_handler(MessageHandler(filters.VOICE, handle_voice))
    return app


def run_bot() -> None:
    app = build_app()
    logger.info("Telegram bot iniciado.")
    app.run_polling()
