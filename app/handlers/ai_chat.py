
import logging

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes

from app.services.gemini_service import generate_answer

from app.services.user_service import register_user

from app.services.usage_service import (
    reserve_question,
    refund_question,
    complete_question,
    get_usage_summary
)

from app.utils.constants import MAX_QUESTION_LENGTH


logger = logging.getLogger(__name__)


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    question = update.message.text.strip()

    if not question:
        return

    if len(question) > MAX_QUESTION_LENGTH:

        await update.message.reply_text(
            "Please ask a question under 2000 characters."
        )

        return

    user = await register_user(
        update.effective_user
    )

    telegram_id = user["telegram_id"]

    if not user["is_active"]:

        await update.message.reply_text(
            "Your account is currently inactive."
        )

        return

    # Reserve quota before calling Gemini
    reservation = await reserve_question(
        telegram_id
    )

    if reservation is None:

        await update.message.reply_text(
            "🚫 Question unavailable\n\n"

            "You may have reached your daily limit "
            "or your account may be restricted.\n\n"

            "Daily limits reset at 12 AM IST.\n\n"

            "/usage - Check remaining questions\n"
            "/plans - View subscription plans\n"
            "/upgrade - Upgrade your plan"
        )

        return

    reservation_date = reservation["usage_date"]

    # Typing indicator is optional
    try:

        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action=ChatAction.TYPING
        )

    except Exception:

        logger.warning("Typing indicator failed")

    # Generate AI answer
    try:

        answer = await generate_answer(question)

        if not answer or not answer.strip():
            raise ValueError("Empty AI response")

    except Exception as error:

        await refund_question(
            telegram_id,
            reservation_date
        )

        logger.error(
            "AI request failed: %s",
            type(error).__name__
        )

        await update.message.reply_text(
            "⚠️ AI service temporarily unavailable.\n\n"
            "Your reserved question has been refunded."
        )

        return

    # Record successful AI generation
    await complete_question(telegram_id)

    usage = get_usage_summary(reservation)

    # Send answer in smaller messages
    for i in range(0, len(answer), 2000):

        await update.message.reply_text(
            answer[i:i + 2000]
        )

    await update.message.reply_text(
        f"📊 Questions remaining: "
        f"{usage['remaining']}/{usage['daily_limit']}\n"
        f"Plan: {usage['plan'].upper()}"
    )
