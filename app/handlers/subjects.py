
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import ContextTypes

from app.utils.subjects import (
    SUBJECTS,
    NOTE_MODES
)

from app.services.user_service import register_user

from app.services.subscription_service import (
    get_effective_plan
)

from app.services.notes_service import (
    get_or_generate_notes
)

from app.services.usage_service import (
    reserve_question,
    refund_question,
    complete_question
)


logger = logging.getLogger(__name__)


# Create subject selection keyboard

def subject_keyboard():

    buttons = []

    for subject_id, subject in SUBJECTS.items():

        buttons.append(
            InlineKeyboardButton(
                text=(
                    f"{subject['icon']} "
                    f"{subject['name']}"
                ),
                callback_data=f"sub:{subject_id}"
            )
        )

    keyboard = [
        buttons[i:i + 2]
        for i in range(0, len(buttons), 2)
    ]

    return InlineKeyboardMarkup(keyboard)


# /subjects command

async def subjects(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await register_user(update.effective_user)

    await update.message.reply_text(
        "📚 STUDYSIMPLER LEARNING CENTER\n\n"
        "Choose your subject:",

        reply_markup=subject_keyboard()
    )


# Handle subject selection

async def subject_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    subject_id = query.data.split(":")[1]

    subject = SUBJECTS.get(subject_id)

    if subject is None:
        return

    keyboard = []

    for index, topic in enumerate(subject["topics"]):

        keyboard.append([
            InlineKeyboardButton(
                text=topic,

                callback_data=(
                    f"topic:{subject_id}:{index}"
                )
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            "⬅️ Back to Subjects",
            callback_data="subjects_back"
        )
    ])

    await query.edit_message_text(

        text=(
            f"{subject['icon']} "
            f"{subject['name']}\n\n"
            "Choose a topic:"
        ),

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Handle topic selection

async def topic_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    _, subject_id, index = query.data.split(":")

    topic_index = int(index)

    subject = SUBJECTS.get(subject_id)

    if subject is None:
        return

    if not 0 <= topic_index < len(subject["topics"]):
        return

    topic = subject["topics"][topic_index]

    keyboard = []

    for mode_id, mode in NOTE_MODES.items():

        lock = " 🔒" if mode["premium"] else ""

        keyboard.append([
            InlineKeyboardButton(

                text=(
                    f"{mode['icon']} "
                    f"{mode['name']}{lock}"
                ),

                callback_data=(
                    f"note:{subject_id}:"
                    f"{topic_index}:{mode_id}"
                )
            )
        ])

    keyboard.append([
        InlineKeyboardButton(
            "⬅️ Back to Topics",
            callback_data=f"sub:{subject_id}"
        )
    ])

    await query.edit_message_text(

        text=(
            f"📚 {subject['name']}\n\n"
            f"Topic: {topic}\n\n"
            "Choose your learning format:\n\n"
            "Each note request uses one daily question."
        ),

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Handle note generation

async def note_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    _, subject_id, index, mode = query.data.split(":")

    topic_index = int(index)

    subject = SUBJECTS.get(subject_id)

    mode_data = NOTE_MODES.get(mode)

    if subject is None or mode_data is None:
        return

    if not 0 <= topic_index < len(subject["topics"]):
        return

    topic = subject["topics"][topic_index]

    user = await register_user(
        update.effective_user
    )

    telegram_id = user["telegram_id"]

    if not user["is_active"]:

        await query.message.reply_text(
            "Your account is inactive."
        )

        return

    # Check premium access

    plan = get_effective_plan(user)

    if mode_data["premium"] and plan == "free":

        await query.message.reply_text(
            "🔒 PREMIUM CONTENT\n\n"
            "This learning format is available "
            "for Premium and Pro users.\n\n"
            "/plans - View subscription plans\n"
            "/upgrade - Upgrade your account"
        )

        return

    # Reserve daily question quota

    reservation = await reserve_question(
        telegram_id
    )

    if reservation is None:

        await query.message.reply_text(
            "🚫 No daily questions available.\n\n"
            "/usage - Check your daily usage"
        )

        return

    reservation_date = reservation["usage_date"]

    # Recheck premium access using the updated user

    if (
        mode_data["premium"]
        and get_effective_plan(reservation) == "free"
    ):

        await refund_question(
            telegram_id,
            reservation_date
        )

        await query.message.reply_text(
            "Your premium subscription is unavailable."
        )

        return

    try:

        await query.edit_message_text(
            f"⏳ Preparing your study notes...\n\n"
            f"Topic: {topic}\n"
            f"Format: {mode_data['name']}"
        )

        result = await get_or_generate_notes(
            subject_id,
            topic_index,
            mode
        )

    except Exception as error:

        await refund_question(
            telegram_id,
            reservation_date
        )

        logger.error(
            "Notes generation failed: %s",
            type(error).__name__
        )

        await query.message.reply_text(
            "⚠️ Unable to prepare notes.\n"
            "Your question quota has been refunded.\n\n"
            "Use /subjects to try again."
        )

        return

    # Record successful note retrieval

    await complete_question(telegram_id)

    content = result["content"]

    source = (
        "Saved study notes"
        if result["cached"]
        else "AI-generated study notes"
    )

    await query.edit_message_text(

        f"📖 {topic}\n\n"
        f"Subject: {subject['name']}\n"
        f"Format: {mode_data['name']}\n"
        f"Source: {source}"
    )

    # Send content in smaller messages

    for i in range(0, len(content), 2000):

        await query.message.reply_text(
            content[i:i + 2000]
        )

    keyboard = [
        [
            InlineKeyboardButton(
                "📚 More Topics",
                callback_data=f"sub:{subject_id}"
            )
        ],
        [
            InlineKeyboardButton(
                "🏠 All Subjects",
                callback_data="subjects_back"
            )
        ]
    ]

    await query.message.reply_text(

        "✅ Study notes ready!\n\n"
        "AI-generated content may contain errors.\n"
        "Verify important facts with your textbooks.\n\n"
        "/usage - Check remaining questions",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# Back to main subject menu

async def subjects_back(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    await query.edit_message_text(

        "📚 STUDYSIMPLER LEARNING CENTER\n\n"
        "Choose your subject:",

        reply_markup=subject_keyboard()
    )
