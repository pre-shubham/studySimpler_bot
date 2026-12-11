
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import ContextTypes

from app.utils.subjects import SUBJECTS

from app.utils.constants import (
    INTERVIEW_PLANS,
    MAX_INTERVIEW_ANSWER_LENGTH
)

from app.utils.learning import (
    run_learning_task,
    QuotaExceeded,
    is_private_callback
)

from app.services.user_service import register_user

from app.services.subscription_service import (
    get_effective_plan
)

from app.services.interview_service import (
    create_interview,
    get_active_interview,
    claim_interview_answer,
    evaluate_interview,
    reset_interview,
    cancel_interview,
    get_interview_history
)


logger = logging.getLogger(__name__)


async def send_interview_question(message, interview):

    await message.reply_text(

        "💼 TECHNICAL INTERVIEW\n\n"

        f"Topic: {interview['topic']}\n\n"

        f"Question:\n{interview['question']}\n\n"

        "Send your answer as a normal text message.\n\n"

        "/cancelinterview - Exit interview"
    )


# /interview command

async def interview_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = await register_user(
        update.effective_user
    )

    if not user["is_active"]:

        await update.message.reply_text(
            "Your account is inactive."
        )

        return

    plan = get_effective_plan(user)

    if plan not in INTERVIEW_PLANS:

        await update.message.reply_text(
            "🔒 Mock interviews require Premium or Pro.\n\n"
            "/plans - View subscription plans"
        )

        return

    active = await get_active_interview(
        user["telegram_id"]
    )

    if active:

        if active["status"] == "evaluating":

            await update.message.reply_text(
                "Your answer is being evaluated."
            )

        else:

            await send_interview_question(
                update.message,
                active
            )

        return

    keyboard = []

    for subject_id, subject in SUBJECTS.items():

        keyboard.append([
            InlineKeyboardButton(
                subject["name"],
                callback_data=f"is:{subject_id}"
            )
        ])

    await update.message.reply_text(

        "💼 MOCK INTERVIEW CENTER\n\n"
        "Select your interview subject:",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Select interview subject

async def interview_subject_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    if not is_private_callback(update):
        return

    subject_id = query.data.split(":")[1]

    subject = SUBJECTS.get(subject_id)

    if subject is None:
        return

    keyboard = []

    for index, topic in enumerate(subject["topics"]):

        keyboard.append([
            InlineKeyboardButton(
                topic,
                callback_data=f"it:{subject_id}:{index}"
            )
        ])

    await query.edit_message_text(

        "Choose your interview topic:\n\n"

        "Question generation and answer evaluation "
        "each use one daily question.",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Generate interview question

async def interview_topic_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    if not is_private_callback(update):
        return

    _, subject_id, index = query.data.split(":")

    subject = SUBJECTS.get(subject_id)

    index = int(index)

    if subject is None:
        return

    if not 0 <= index < len(subject["topics"]):
        return

    user = await register_user(
        update.effective_user
    )

    telegram_id = user["telegram_id"]

    if not user["is_active"]:
        return

    if get_effective_plan(user) not in INTERVIEW_PLANS:

        await query.message.reply_text(
            "Premium subscription required."
        )

        return

    active = await get_active_interview(
        telegram_id
    )

    if active:

        await query.message.reply_text(
            "You already have an unfinished interview."
        )

        return

    topic = subject["topics"][index]

    try:

        await query.edit_message_text(
            "⏳ Preparing your interview question..."
        )

        interview = await run_learning_task(

            telegram_id,

            lambda: create_interview(
                telegram_id=telegram_id,
                subject_id=subject_id,
                subject_name=subject["name"],
                topic=topic
            )
        )

    except QuotaExceeded:

        await query.message.reply_text(
            "Daily question limit reached."
        )

        return

    except Exception as error:

        logger.error(
            "Interview generation failed: %s",
            type(error).__name__
        )

        await query.message.reply_text(
            "Unable to generate interview question."
        )

        return

    await send_interview_question(
        query.message,
        interview
    )


# Process student's written answer

async def handle_interview_answer(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    telegram_id = update.effective_user.id

    active = await get_active_interview(
        telegram_id
    )

    # No active interview.
    # Let the normal AI chat handler process the message.

    if active is None:
        return False

    user = await register_user(
        update.effective_user
    )

    if not user["is_active"]:

        await update.message.reply_text(
            "Your account is inactive."
        )

        return True

    if get_effective_plan(user) not in INTERVIEW_PLANS:

        await update.message.reply_text(
            "Premium subscription required.\n"
            "/cancelinterview - Exit interview"
        )

        return True

    if active["status"] == "evaluating":

        await update.message.reply_text(
            "Please wait. Evaluating your previous answer."
        )

        return True

    answer = update.message.text.strip()

    if (
        not answer
        or len(answer) > MAX_INTERVIEW_ANSWER_LENGTH
    ):

        await update.message.reply_text(
            "Enter an answer between 1 and 2000 characters."
        )

        return True

    interview = await claim_interview_answer(
        telegram_id,
        answer
    )

    if interview is None:

        await update.message.reply_text(
            "Your interview state has changed.\n"
            "Use /interview to continue."
        )

        return True

    try:

        await update.message.reply_text(
            "⏳ Evaluating your technical answer..."
        )

        evaluation = await run_learning_task(

            telegram_id,

            lambda: evaluate_interview(interview)
        )

    except QuotaExceeded:

        await reset_interview(interview["_id"])

        await update.message.reply_text(
            "Daily question limit reached.\n"
            "You can submit your answer later."
        )

        return True

    except Exception as error:

        await reset_interview(interview["_id"])

        logger.error(
            "Interview evaluation failed: %s",
            type(error).__name__
        )

        await update.message.reply_text(
            "Evaluation failed. Please submit your answer again."
        )

        return True

    feedback = (

        "📝 INTERVIEW EVALUATION\n\n"

        f"Score: {evaluation['score']}/10\n\n"

        f"Strengths:\n{evaluation['strengths']}\n\n"

        f"Improvements:\n{evaluation['improvements']}\n\n"

        f"Model Answer:\n{evaluation['ideal_answer']}\n\n"

        "This is AI-generated practice feedback, "
        "not an official hiring assessment.\n\n"

        "/interview - Practice another question\n"

        "/interviewhistory - View previous scores"
    )

    for i in range(0, len(feedback), 2000):

        await update.message.reply_text(
            feedback[i:i + 2000]
        )

    return True


# /cancelinterview command

async def cancel_interview_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    cancelled = await cancel_interview(
        update.effective_user.id
    )

    if cancelled:

        await update.message.reply_text(
            "Interview cancelled."
        )

    else:

        await update.message.reply_text(
            "No waiting interview found, "
            "or evaluation is in progress."
        )


# /interviewhistory command

async def interview_history_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    history = await get_interview_history(
        update.effective_user.id
    )

    if not history:

        await update.message.reply_text(
            "No completed interviews yet."
        )

        return

    lines = ["📊 RECENT INTERVIEW HISTORY\n"]

    for i, interview in enumerate(history, start=1):

        evaluation = interview["evaluation"]

        lines.append(
            f"{i}. {interview['topic']}\n"
            f"Score: {evaluation['score']}/10\n"
        )

    await update.message.reply_text(
        "\n".join(lines)
    )
