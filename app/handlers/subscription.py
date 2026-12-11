
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)

from telegram.ext import ContextTypes

from app.utils.constants import PLANS


async def plans(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = "🚀 STUDYSIMPLER SUBSCRIPTION PLANS\n\n"

    for plan in PLANS.values():

        message += (
            f"📚 {plan['name'].upper()}\n"

            f"Target price: ₹{plan['price']}/month\n"

            f"Questions: {plan['daily_limit']}/day\n\n"
        )

    message += (
        "Paid plans are coming soon.\n\n"
        "All daily limits reset at 12 AM IST."
    )

    keyboard = [
        [
            InlineKeyboardButton(
                "⭐ Premium",
                callback_data="upgrade_premium"
            )
        ],

        [
            InlineKeyboardButton(
                "👑 Pro",
                callback_data="upgrade_pro"
            )
        ]
    ]

    await update.message.reply_text(
        message,

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def upgrade(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    await plans(update, context)


async def upgrade_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    selected_plan = query.data.replace(
        "upgrade_", "", 1
    )

    if selected_plan not in ("premium", "pro"):
        return

    plan = PLANS[selected_plan]

    await query.edit_message_text(
        f"🚀 {plan['name'].upper()} PLAN\n\n"

        f"Target price: ₹{plan['price']}/month\n"

        f"Daily questions: {plan['daily_limit']}\n\n"

        "Payment integration is coming soon.\n\n"

        "Your current subscription has not changed."
    )
