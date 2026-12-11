
import os
import logging

from dotenv import load_dotenv
from telegram import BotCommand

from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters
)

from app.database import connect_db, close_db

from app.handlers.start import start, help_command
from app.handlers.ai_chat import handle_message
from app.handlers.profile import profile
from app.handlers.usage import usage

from app.handlers.subscription import (
    plans,
    upgrade,
    upgrade_callback
)

from app.handlers.subjects import (
    subjects,
    subject_callback,
    topic_callback,
    note_callback,
    subjects_back
)


load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.WARNING)

logger = logging.getLogger(__name__)


# Application startup

async def post_init(application: Application):

    await connect_db()

    await application.bot.set_my_commands([
        BotCommand("start", "Start StudySimplerBot"),
        BotCommand("subjects", "Explore engineering subjects"),
        BotCommand("profile", "View your profile"),
        BotCommand("usage", "Check daily usage"),
        BotCommand("plans", "View subscription plans"),
        BotCommand("upgrade", "Upgrade subscription"),
        BotCommand("help", "Get help")
    ])


# Application shutdown

async def post_shutdown(application: Application):

    await close_db()


# Global error handler

async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Bot error: %s",
        type(context.error).__name__
    )


# Main function

def main():

    if not TOKEN:
        raise ValueError("Telegram token is missing")

    app = (
        Application.builder()

        .token(TOKEN)

        .connect_timeout(30)
        .read_timeout(60)
        .write_timeout(30)
        .pool_timeout(30)

        .get_updates_connect_timeout(30)
        .get_updates_read_timeout(60)

        .concurrent_updates(4)

        .post_init(post_init)
        .post_shutdown(post_shutdown)

        .build()
    )

    private = filters.ChatType.PRIVATE

    # ==============================
    # Command handlers
    # ==============================

    app.add_handler(
        CommandHandler(
            "start", start, filters=private
        )
    )

    app.add_handler(
        CommandHandler(
            "help", help_command, filters=private
        )
    )

    app.add_handler(
        CommandHandler(
            "profile", profile, filters=private
        )
    )

    app.add_handler(
        CommandHandler(
            "usage", usage, filters=private
        )
    )

    app.add_handler(
        CommandHandler(
            "plans", plans, filters=private
        )
    )

    app.add_handler(
        CommandHandler(
            "upgrade", upgrade, filters=private
        )
    )

    # Day 5 subject command

    app.add_handler(
        CommandHandler(
            "subjects", subjects, filters=private
        )
    )

    # ==============================
    # Subscription callback
    # ==============================

    app.add_handler(
        CallbackQueryHandler(
            upgrade_callback,
            pattern=r"^upgrade_(premium|pro)$"
        )
    )

    # ==============================
    # Day 5 subject callbacks
    # ==============================

    app.add_handler(
        CallbackQueryHandler(
            subject_callback,
            pattern=r"^sub:[a-z]+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            topic_callback,
            pattern=r"^topic:[a-z]+:\d+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            note_callback,
            pattern=(
                r"^note:[a-z]+:\d+:"
                r"(detailed|revision|exam|interview|advanced)$"
            )
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            subjects_back,
            pattern=r"^subjects_back$"
        )
    )

    # ==============================
    # Normal AI text messages
    # ==============================

    app.add_handler(
        MessageHandler(
            filters.TEXT
            & private
            & ~filters.COMMAND,
            handle_message
        )
    )

    # Register global error handler

    app.add_error_handler(error_handler)

    print("Starting StudySimplerBot...")

    # Start the bot

    app.run_polling()


if __name__ == "__main__":

    main()
