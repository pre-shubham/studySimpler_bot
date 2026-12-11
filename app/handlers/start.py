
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

        "📚 DSA\n"
        "📚 DBMS\n"
        "📚 Operating Systems\n"
        "📚 Computer Networks\n"
        "🐍 Python\n"
        "🎯 GATE Preparation\n"
        "💼 Placement Preparation\n\n"

        f"Current plan: {stats['plan'].upper()}\n"

        f"Questions remaining today: "
        f"{stats['remaining']}\n\n"

        "Ask me any engineering question!\n\n"
        "/subjects - Explore subjects and study notes\n"

        "/profile - Your profile\n"
        "/usage - Daily question usage\n"
        "/plans - Subscription plans\n"
        "/upgrade - Upgrade plan\n"
        "/help - Available commands"
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await update.message.reply_text(

        "🤖 STUDYSIMPLER HELP\n\n"

        "/start - Start the bot\n"

        "/profile - View your profile\n"

        "/usage - Check daily question usage\n"

        "/plans - View subscription plans\n"
        
        "/subjects - Explore subjects and study notes\n"

        "/upgrade - Upgrade subscription\n"

        "/help - Get help\n\n"

        "Send any engineering-related question "
        "to receive an AI-generated answer."
    )
