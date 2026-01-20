from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Updater,
    CommandHandler,
    CallbackQueryHandler,
    CallbackContext
)

BOT_TOKEN = "YOUR_BOT_TOKEN_HERE"
ADMIN_USERNAME = "nmmsmod"   # @ ke bina

# Temporary user data store
USER_DATA = {}

# /start handler
def start(update: Update, context: CallbackContext):
    user = update.effective_user
    args = context.args

    if not args or not args[0].startswith("DEVICEID_"):
        update.message.reply_text(
            "❌ Device ID not found.\n"
            "Please use Get Key from the app."
        )
        return

    device_id = args[0].replace("DEVICEID_", "")

    USER_DATA[user.id] = {
        "device_id": device_id,
        "username": user.username
    }

    keyboard = [
        [InlineKeyboardButton("15 Days ₹1500", callback_data="PLAN_15")],
        [InlineKeyboardButton("1 Month ₹2700", callback_data="PLAN_30")]
    ]

    update.message.reply_text(
        f"✅ Device ID received:\n{device_id}\n\n"
        "Please select a plan 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# Plan selection handler
def plan_handler(update: Update, context: CallbackContext):
    query = update.callback_query
    user = query.from_user
    query.answer()

    if user.id not in USER_DATA:
        query.edit_message_text("❌ Session expired. Please start again.")
        return

    plan_map = {
        "PLAN_15": "15 Days ₹1500",
        "PLAN_30": "1 Month ₹2700"
    }

    plan = plan_map.get(query.data)
    USER_DATA[user.id]["plan"] = plan

    data = USER_DATA[user.id]
    username = f"@{user.username}" if user.username else "N/A"

    message = (
        "👤 Telegram User: " + username + "\n"
        "📱 Device ID:\n" + data["device_id"] + "\n"
        "📦 Plan:\n" + plan
    )

    admin_link = (
        "https://t.me/" + ADMIN_USERNAME +
        "?text=" + message.replace(" ", "%20").replace("\n", "%0A")
    )

    keyboard = [
        [InlineKeyboardButton("📨 SEND REQUEST TO ADMIN", url=admin_link)]
    ]

    query.edit_message_text(
        "📋 Request ready!\n\n"
        "Click the button below and press SEND 👇",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def main():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CallbackQueryHandler(plan_handler, pattern="PLAN_"))

    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
