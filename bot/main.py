import logging
from pathlib import Path
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from bot.config import (
    BOT_TOKEN,
    CLAIM_SECRET,
    PORT,
    RENDER_EXTERNAL_URL,
    TARGET_CHAT_ID,
    TARGET_USERNAME,
    WEBHOOK_SECRET,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

STATE_FILE = Path("recipient_id.txt")


def get_recipient_id() -> str:
    if TARGET_CHAT_ID:
        return TARGET_CHAT_ID
    if STATE_FILE.exists():
        return STATE_FILE.read_text(encoding="utf-8").strip()
    return ""


def save_recipient_id(chat_id: int) -> None:
    STATE_FILE.write_text(str(chat_id), encoding="utf-8")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not update.message or not update.effective_chat:
        return

    # Check if your friend clicked the special claim link: /start <CLAIM_SECRET>
    if context.args and context.args[0] == CLAIM_SECRET:
        save_recipient_id(update.effective_chat.id)
        await update.message.reply_text(
            "You are now registered as the recipient! "
            "Share your bot link with others—all anonymous messages sent here will come straight to you."
        )
        return

    recipient_hint = f" for @{TARGET_USERNAME}" if TARGET_USERNAME else ""
    await update.message.reply_text(
        f"Send any text message here and I will deliver it anonymously{recipient_hint}."
    )


async def send_anonymous_to_target(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    if not update.message or not update.message.text:
        return

    recipient_id = get_recipient_id()
    if not recipient_id:
        await update.message.reply_text(
            "This bot hasn't been claimed by its owner yet."
        )
        return

    anon_body = update.message.text.strip()
    header = (
        f"Anonymous message for @{TARGET_USERNAME}:"
        if TARGET_USERNAME
        else "Anonymous message:"
    )

    try:
        await context.bot.send_message(
            chat_id=int(recipient_id),
            text=f"{header}\n\n{anon_body}",
        )
        await update.message.reply_text("Sent anonymously.")
    except Exception as exc:
        logger.error("Failed to deliver anonymous message: %s", exc)
        await update.message.reply_text("Could not deliver the message right now.")


def build_app() -> Application:
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN environment variable is required.")

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, send_anonymous_to_target)
    )
    return app


def main() -> None:
    app = build_app()
    webhook_path = "telegram"

    if RENDER_EXTERNAL_URL:
        webhook_url = f"{RENDER_EXTERNAL_URL}/{webhook_path}"
        logger.info("Starting webhook server on 0.0.0.0:%s -> %s", PORT, webhook_url)
        app.run_webhook(
            listen="0.0.0.0",
            port=PORT,
            url_path=webhook_path,
            webhook_url=webhook_url,
            secret_token=WEBHOOK_SECRET,
        )
    else:
        logger.info("No RENDER_EXTERNAL_URL found; running local polling...")
        app.run_polling()


if __name__ == "__main__":
    main()