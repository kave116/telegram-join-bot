import os
import logging

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ["BOT_TOKEN"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"].rstrip("/")
PORT = int(os.environ.get("PORT", 10000))

CHANNELS = [
    ("@siasefidMuzix", "https://t.me/siasefidMuzix", "عضویت در کانال اول"),
    ("@esreftekdizisii", "https://t.me/esreftekdizisii", "عضویت در کانال دوم"),
]

GROUP_LINK = "https://t.me/+ndn8KBIFpU0yYWI0"


def keyboard():
    buttons = [
        [InlineKeyboardButton(title, url=link)]
        for channel, link, title in CHANNELS
    ]
    buttons.append([
        InlineKeyboardButton("✅ تأیید عضویت", callback_data="check")
    ])
    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    logger.info("START received from user %s", update.effective_user.id)

    await update.message.reply_text(
        "سلام! 👋\n\nبرای دریافت لینک گروه، ابتدا عضو هر دو کانال شو و سپس دکمه تأیید عضویت رو بزن.",
        reply_markup=keyboard()
    )


async def check(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    for channel, link, title in CHANNELS:
        try:
            member = await context.bot.get_chat_member(
                chat_id=channel,
                user_id=query.from_user.id
            )

            if member.status not in ("member", "administrator", "creator"):
                await query.edit_message_text(
                    "❌ هنوز عضو هر دو کانال نشدی.\nعضو کانال‌ها شو و دوباره تأیید کن.",
                    reply_markup=keyboard()
                )
                return

        except Exception:
            logger.exception("Membership check failed for %s", channel)
            await query.edit_message_text(
                "⚠️ بررسی عضویت ناموفق بود. لطفاً دوباره تلاش کن."
            )
            return

    await query.edit_message_text(
        f"🎉 عضویتت تأیید شد!\n\nلینک ورود به گروه:\n{GROUP_LINK}"
    )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception("Telegram update error:", exc_info=context.error)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check, pattern="^check$"))
    app.add_error_handler(error_handler)

    logger.info("Starting webhook on port %s", PORT)

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram-webhook",
        webhook_url=f"{RENDER_URL}/telegram-webhook",
    )


if __name__ == "__main__":
    main()
