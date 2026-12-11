
from telegram import Update

from telegram.ext import ContextTypes

from app.services.user_service import register_user

from app.services.usage_service import get_usage_summary


async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = await register_user(
        update.effective_user
    )

    stats = get_usage_summary(user)

    await update.message.reply_text(

        f"Hello {user['first_name']}! 👋\n\n"

        "Welcome to StudySimplerBot 🚀\n\n"

        "Your Personal AI Engineering Mentor\n\n"

        f"Plan: {stats['plan'].upper()}\n"

        f"Questions remaining: {stats['remaining']}\n\n"

        "📚 LEARNING CENTER\n\n"

        "/subjects - Study notes\n"

        "/quiz - Practice MCQ quizzes\n"

        "/interview - Mock technical interview\n\n"

        "📊 ACCOUNT\n\n"

        "/profile - Your profile\n"

        "/usage - Daily usage\n"

        "/plans - Subscription plans\n"

        "/upgrade - Upgrade subscription\n"

        "/help - All available commands\n\n"

        "Or send any engineering question!"
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(

        "🤖 STUDYSIMPLER HELP\n\n"

        "📚 LEARNING\n"

        "/subjects - Explore subjects\n"

        "/quiz - Start or resume quiz\n"

        "/quizhistory - Quiz history\n"

        "/cancelquiz - Cancel quiz\n\n"

        "💼 INTERVIEW\n"

        "/interview - Mock interview\n"

        "/interviewhistory - Interview history\n"

        "/cancelinterview - Exit interview\n\n"

        "👤 ACCOUNT\n"

        "/profile - Your profile\n"

        "/usage - Daily usage\n"

        "/plans - Subscription plans\n"

        "/upgrade - Upgrade subscription\n"

        "/start - Main menu\n"

        "/help - Get help\n\n"

        "Send any engineering question for AI assistance."
    )
