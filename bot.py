import os
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")

CHANNELS = [
    ("@siasefidMuzix", "https://t.me/siasefidMuzix", "عضویت در کانال اول"),
    ("@esreftekdizisii", "https://t.me/esreftekdizisii", "عضویت در کانال دوم"),
]

GROUP_LINK = "https://t.me/+ndn8KBIFpU0yYWI0"


def make_keyboard():
    buttons = []

    for username, link, title in CHANNELS:
        buttons.append([InlineKeyboardButton(title, url=link)])

    buttons.append([
        InlineKeyboardButton("✅ تأیید عضویت", callback_data="check")
    ])

    return InlineKeyboardMarkup(buttons)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "سلام! 👋\n\n"
        "برای دریافت لینک ورود به گروه، ابتدا عضو هر دو کانال زیر شو "
        "و سپس دکمه تأیید عضویت رو بزن.",
        reply_markup=make_keyboard()
    )


async def check_membership(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id

    for channel, link, title in CHANNELS:
        try:
            member = await context.bot.get_chat_member(
                chat_id=channel,
                user_id=user_id
            )

            if member.status not in ("member", "administrator", "creator"):
                await query.edit_message_text(
                    "❌ هنوز عضو همه کانال‌ها نشدی!\n\n"
                    "ابتدا در هر دو کانال عضو شو و دوباره تأیید رو بزن.",
                    reply_markup=make_keyboard()
                )
                return

        except Exception:
            await query.edit_message_text(
                "⚠️ بررسی عضویت انجام نشد.\n"
                "لطفاً کمی بعد دوباره تلاش کن."
            )
            return

    await query.edit_message_text(
        "🎉 عضویتت در هر دو کانال تأیید شد!\n\n"
        "از لینک زیر وارد گروه شو:\n"
        f"{GROUP_LINK}"
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است.")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(check_membership, pattern="^check$"))

    app.run_polling()


if __name__ == "__main__":
    main()
