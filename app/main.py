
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

# Existing handlers

from app.handlers.start import start, help_command

from app.handlers.profile import profile

from app.handlers.usage import usage

from app.handlers.subscription import (
    plans,
    upgrade,
    upgrade_callback
)

# Day 5 handlers

from app.handlers.subjects import (
    subjects,
    subject_callback,
    topic_callback,
    note_callback,
    subjects_back
)

# Day 6 quiz handlers

from app.handlers.quiz import (
    quiz_command,
    quiz_subject_callback,
    quiz_topic_callback,
    quiz_difficulty_callback,
    quiz_answer_callback,
    cancel_quiz_command,
    quiz_history_command
)

# Day 6 interview handlers

from app.handlers.interview import (
    interview_command,
    interview_subject_callback,
    interview_topic_callback,
    cancel_interview_command,
    interview_history_command
)

# Day 6 message router

from app.handlers.message_router import route_message


load_dotenv()

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

logging.basicConfig(level=logging.WARNING)

logger = logging.getLogger(__name__)


async def post_init(application: Application):

    await connect_db()

    await application.bot.set_my_commands([

        BotCommand("start", "Start StudySimplerBot"),

        BotCommand("subjects", "Explore study notes"),

        BotCommand("quiz", "Start a quiz"),

        BotCommand("quizhistory", "View quiz history"),

        BotCommand("cancelquiz", "Cancel current quiz"),

        BotCommand("interview", "Mock technical interview"),

        BotCommand("interviewhistory", "Interview history"),

        BotCommand("cancelinterview", "Cancel interview"),

        BotCommand("profile", "View your profile"),

        BotCommand("usage", "Check daily usage"),

        BotCommand("plans", "View subscription plans"),

        BotCommand("upgrade", "Upgrade subscription"),

        BotCommand("help", "Get help")
    ])


async def post_shutdown(application: Application):

    await close_db()


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE
):

    logger.error(
        "Bot error: %s",
        type(context.error).__name__
    )


def main():

    if not TOKEN:

        raise ValueError(
            "Telegram token is missing"
        )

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

    commands = {

        "start": start,

        "help": help_command,

        "profile": profile,

        "usage": usage,

        "plans": plans,

        "upgrade": upgrade,

        "subjects": subjects,

        "quiz": quiz_command,

        "quizhistory": quiz_history_command,

        "cancelquiz": cancel_quiz_command,

        "interview": interview_command,

        "interviewhistory": interview_history_command,

        "cancelinterview": cancel_interview_command
    }

    for command, handler in commands.items():

        app.add_handler(
            CommandHandler(
                command,
                handler,
                filters=private
            )
        )

    # ==============================
    # Subscription callbacks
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
    # Day 6 quiz callbacks
    # ==============================

    app.add_handler(
        CallbackQueryHandler(
            quiz_subject_callback,
            pattern=r"^qs:[a-z]+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            quiz_topic_callback,
            pattern=r"^qt:[a-z]+:\d+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            quiz_difficulty_callback,
            pattern=(
                r"^qd:[a-z]+:\d+:"
                r"(easy|medium|hard)$"
            )
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            quiz_answer_callback,
            pattern=r"^qa:[a-f0-9]{24}:\d+:[0-3]$"
        )
    )

    # ==============================
    # Day 6 interview callbacks
    # ==============================

    app.add_handler(
        CallbackQueryHandler(
            interview_subject_callback,
            pattern=r"^is:[a-z]+$"
        )
    )

    app.add_handler(
        CallbackQueryHandler(
            interview_topic_callback,
            pattern=r"^it:[a-z]+:\d+$"
        )
    )

    # ==============================
    # Message router
    # ==============================

    app.add_handler(
        MessageHandler(
            filters.TEXT
            & private
            & ~filters.COMMAND,

            route_message
        )
    )

    app.add_error_handler(error_handler)

    print("Starting StudySimplerBot...")

    app.run_polling()


if __name__ == "__main__":

    main()
