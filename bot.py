import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

BOT_TOKEN = os.environ["BOT_TOKEN"]
RENDER_URL = os.environ["RENDER_EXTERNAL_URL"]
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
    await update.message.reply_text(
        "سلام! 👋\n\n"
        "برای دریافت لینک گروه، ابتدا عضو هر دو کانال شو "
        "و سپس دکمه تأیید عضویت رو بزن.",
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
                    "❌ هنوز عضو هر دو کانال نشدی.\n"
                    "عضو کانال‌ها شو و دوباره تأیید کن.",
                    reply_markup=keyboard()
                )
                return

        except Exception:
            await query.edit_message_text(
                "⚠️ بررسی عضویت ناموفق بود. لطفاً دوباره تلاش کن."
            )
            return

    await query.edit_message_text(
        "🎉 عضویتت تأیید شد!\n\n"
        f"لینک ورود به گروه:\n{GROUP_LINK}"
    )


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check, pattern="^check$"))

    app.run_webhook(
        listen="0.0.0.0",
        port=PORT,
        url_path="telegram-webhook",
        webhook_url=f"{RENDER_URL}/telegram-webhook",
    )


if __name__ == "__main__":
    main()
