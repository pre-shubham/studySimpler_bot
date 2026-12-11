
from app.services.usage_service import (
    reserve_question,
    refund_question,
    complete_question
)


class QuotaExceeded(Exception):
    pass


async def run_learning_task(
    telegram_id,
    task
):

    reservation = await reserve_question(
        telegram_id
    )

    if reservation is None:
        raise QuotaExceeded(
            "No daily questions available"
        )

    reservation_date = reservation["usage_date"]

    try:

        result = await task()

    except Exception:

        await refund_question(
            telegram_id,
            reservation_date
        )

        raise

    await complete_question(telegram_id)

    return result


def is_private_callback(update):

    chat = update.effective_chat

    return (
        chat is not None
        and chat.type == "private"
    )
