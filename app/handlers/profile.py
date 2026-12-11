
from datetime import timezone
from zoneinfo import ZoneInfo

from telegram import Update
from telegram.ext import ContextTypes

from app.services.user_service import register_user

from app.services.usage_service import get_usage_summary

from app.utils.constants import TIMEZONE


async def profile(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = await register_user(
        update.effective_user
    )

    stats = get_usage_summary(user)

    expiry = user.get("subscription_expiry")

    expiry_text = "Not applicable"

    if stats["plan"] != "free" and expiry:

        if expiry.tzinfo is None:

            expiry = expiry.replace(
                tzinfo=timezone.utc
            )

        expiry_text = expiry.astimezone(
            ZoneInfo(TIMEZONE)
        ).strftime("%d %B %Y, %I:%M %p IST")

    message = (
        "👤 YOUR PROFILE\n\n"

        f"Name: {user['first_name']}\n"

        f"User ID: {user['telegram_id']}\n"

        f"Plan: {stats['plan'].upper()}\n"

        f"Subscription expiry: {expiry_text}\n\n"

        f"Daily limit: {stats['daily_limit']}\n"

        f"Questions used: {stats['used']}\n"

        f"Remaining: {stats['remaining']}\n"

        f"Total questions: "
        f"{stats['total_questions']}\n\n"

        "/usage - Daily usage\n"
        "/plans - Subscription plans\n"
        "/upgrade - Upgrade subscription"
    )

    await update.message.reply_text(message)
