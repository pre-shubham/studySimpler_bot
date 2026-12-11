
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import ContextTypes

from app.utils.subjects import SUBJECTS

from app.utils.constants import (
    QUIZ_QUESTION_LIMITS,
    QUIZ_DIFFICULTIES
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

from app.services.quiz_service import (
    create_quiz,
    get_active_quiz,
    submit_answer,
    cancel_quiz,
    get_quiz_history
)


logger = logging.getLogger(__name__)


# Display current quiz question

async def send_question(message, quiz):

    index = quiz["current_index"]

    if index >= quiz["total_questions"]:
        return

    question = quiz["questions"][index]

    quiz_id = str(quiz["_id"])

    keyboard = []

    for i, option in enumerate(question["options"]):

        keyboard.append([
            InlineKeyboardButton(
                text=f"{chr(65 + i)}. {option}",
                callback_data=f"qa:{quiz_id}:{index}:{i}"
            )
        ])

    await message.reply_text(

        f"🎯 QUIZ: {quiz['topic']}\n\n"

        f"Question {index + 1} "
        f"of {quiz['total_questions']}\n"

        f"Score: {quiz['score']}\n\n"

        f"{question['question']}",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# /quiz command

async def quiz_command(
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

    active = await get_active_quiz(
        user["telegram_id"]
    )

    if active:

        await update.message.reply_text(
            "You have an unfinished quiz.\n"
            "Continuing your quiz..."
        )

        await send_question(
            update.message,
            active
        )

        return

    keyboard = []

    for subject_id, subject in SUBJECTS.items():

        keyboard.append([
            InlineKeyboardButton(
                f"{subject['icon']} {subject['name']}",
                callback_data=f"qs:{subject_id}"
            )
        ])

    await update.message.reply_text(

        "🎯 STUDYSIMPLER QUIZ CENTER\n\n"
        "Select a subject:",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Select quiz subject

async def quiz_subject_callback(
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
                callback_data=f"qt:{subject_id}:{index}"
            )
        ])

    await query.edit_message_text(

        f"📚 {subject['name']}\n\n"
        "Choose a quiz topic:",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Select quiz topic

async def quiz_topic_callback(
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

    keyboard = []

    for difficulty in QUIZ_DIFFICULTIES:

        label = difficulty.capitalize()

        if difficulty == "hard":
            label += " 🔒"

        keyboard.append([
            InlineKeyboardButton(
                label,
                callback_data=(
                    f"qd:{subject_id}:{index}:{difficulty}"
                )
            )
        ])

    await query.edit_message_text(

        f"Topic: {subject['topics'][index]}\n\n"
        "Select difficulty:\n"
        "Quiz generation uses one daily question.",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Generate quiz

async def quiz_difficulty_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    if not is_private_callback(update):
        return

    _, subject_id, index, difficulty = (
        query.data.split(":")
    )

    subject = SUBJECTS.get(subject_id)

    index = int(index)

    if subject is None:
        return

    if not 0 <= index < len(subject["topics"]):
        return

    if difficulty not in QUIZ_DIFFICULTIES:
        return

    user = await register_user(
        update.effective_user
    )

    telegram_id = user["telegram_id"]

    if not user["is_active"]:

        await query.message.reply_text(
            "Your account is inactive."
        )

        return

    plan = get_effective_plan(user)

    if difficulty == "hard" and plan == "free":

        await query.message.reply_text(
            "🔒 Hard quizzes require Premium or Pro.\n"
            "/plans - View subscription plans"
        )

        return

    active = await get_active_quiz(telegram_id)

    if active:

        await query.message.reply_text(
            "Complete or cancel your existing quiz first."
        )

        return

    count = QUIZ_QUESTION_LIMITS[plan]

    topic = subject["topics"][index]

    try:

        await query.edit_message_text(
            f"⏳ Generating {count} quiz questions...\n"
            f"Topic: {topic}"
        )

        quiz = await run_learning_task(
            telegram_id,

            lambda: create_quiz(
                telegram_id=telegram_id,
                subject_id=subject_id,
                subject_name=subject["name"],
                topic=topic,
                difficulty=difficulty,
                count=count
            )
        )

    except QuotaExceeded:

        await query.message.reply_text(
            "Daily question limit reached.\n"
            "/usage - Check remaining questions"
        )

        return

    except Exception as error:

        logger.error(
            "Quiz generation failed: %s",
            type(error).__name__
        )

        await query.message.reply_text(
            "Unable to generate quiz.\n"
            "Use /quiz to try again."
        )

        return

    await send_question(
        query.message,
        quiz
    )


# Process selected answer

async def quiz_answer_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    if not is_private_callback(update):
        return

    _, quiz_id, index, selected = query.data.split(":")

    user = await register_user(
        update.effective_user
    )

    if not user["is_active"]:
        return

    result = await submit_answer(
        telegram_id=user["telegram_id"],
        quiz_id=quiz_id,
        question_index=int(index),
        selected_index=int(selected)
    )

    if result is None:

        await query.message.reply_text(
            "This question is no longer active.\n"
            "Use /quiz to continue."
        )

        return

    quiz = result["quiz"]

    feedback = (
        "✅ Correct answer!"
        if result["correct"]
        else "❌ Incorrect answer"
    )

    await query.edit_message_text(

        f"{feedback}\n\n"

        f"Correct answer: {result['correct_answer']}\n\n"

        f"Explanation:\n{result['explanation']}"
    )

    if quiz["status"] == "completed":

        total = quiz["total_questions"]

        score = quiz["score"]

        percentage = score / total * 100

        await query.message.reply_text(

            "🏆 QUIZ COMPLETED\n\n"

            f"Topic: {quiz['topic']}\n"

            f"Difficulty: {quiz['difficulty']}\n"

            f"Score: {score}/{total}\n"

            f"Correct: {score}\n"

            f"Incorrect: {total - score}\n"

            f"Accuracy: {percentage:.1f}%\n\n"

            "/quiz - Start another quiz\n"

            "/quizhistory - View quiz history"
        )

    else:

        await send_question(
            query.message,
            quiz
        )


# /cancelquiz command

async def cancel_quiz_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    cancelled = await cancel_quiz(
        update.effective_user.id
    )

    message = (
        "Quiz cancelled."
        if cancelled
        else "No active quiz found."
    )

    await update.message.reply_text(message)


# /quizhistory command

async def quiz_history_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    history = await get_quiz_history(
        update.effective_user.id
    )

    if not history:

        await update.message.reply_text(
            "No completed quizzes yet.\n"
            "Use /quiz to start."
        )

        return

    lines = ["📊 RECENT QUIZ HISTORY\n"]

    for i, quiz in enumerate(history, start=1):

        lines.append(
            f"{i}. {quiz['topic']}\n"
            f"Difficulty: {quiz['difficulty']}\n"
            f"Score: {quiz['score']}/"
            f"{quiz['total_questions']}\n"
        )

    await update.message.reply_text(
        "\n".join(lines)
    )
