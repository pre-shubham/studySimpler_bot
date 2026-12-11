
from telegram import Update
from telegram.ext import ContextTypes

from app.services.user_service import register_user

from app.services.usage_service import get_usage_summary


async def usage(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = await register_user(
        update.effective_user
    )

    stats = get_usage_summary(user)

    used = stats["used"]
    limit = stats["daily_limit"]
    remaining = stats["remaining"]

    percentage = min(
        100,
        int((used / limit) * 100)
    )

    filled = percentage // 10

    progress_bar = (
        "█" * filled +
        "░" * (10 - filled)
    )

    message = (
        "📊 YOUR DAILY USAGE\n\n"

        f"Plan: {stats['plan'].upper()}\n"

        f"Daily limit: {limit}\n"

        f"Questions used: {used}\n"

        f"Remaining: {remaining}\n\n"

        f"{progress_bar} {percentage}%\n\n"

        f"Total questions: "
        f"{stats['total_questions']}\n\n"

        "🔄 Resets at 12 AM IST\n\n"

        "/plans - View plans\n"
        "/upgrade - Upgrade subscription"
    )

    await update.message.reply_text(message)
