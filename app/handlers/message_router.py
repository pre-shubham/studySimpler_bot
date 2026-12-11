
from telegram import Update

from telegram.ext import ContextTypes

from app.handlers.ai_chat import handle_message

from app.handlers.interview import (
    handle_interview_answer
)


async def route_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    handled = await handle_interview_answer(
        update,
        context
    )

    if handled:
        return

    await handle_message(
        update,
        context
    )
