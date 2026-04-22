from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    # 1. Define the message text exactly as shown in the screenshot
    text = "There is only 1.5% commission in bot. The lowest on market! "

    # 2. Build the keyboard layout
    # Each list inside the main list represents a row of buttons
    keyboard = [
        # Row 1: Two buttons side-by-side
        [
            InlineKeyboardButton("👤 Profile", callback_data='dummy_profile'),
            InlineKeyboardButton("🤝 Escrow menu", callback_data='dummy_escrow')
        ],
        # Row 2: One wide button
        [
            InlineKeyboardButton("🔍 Check User | ➕ New Deal", callback_data='dummy_check_new')
        ],
        # Row 3: One wide button
        [
            InlineKeyboardButton("💬 Support team", callback_data='dummy_support'),
   
        ]
    ]

    # Create the markup object from the layout
    reply_markup = InlineKeyboardMarkup(keyboard)
    # 3. Send the message with the attached UI
    await update.message.reply_text(text, reply_markup=reply_markup)

if __name__ == '__main__':
    # Replace 'YOUR_BOT_TOKEN' with your actual bot token
    app = ApplicationBuilder().token("8635496922:AAE7MVr-ZZnH3wUkjuH2GuEHiI_HtE4bEYY").build()

    # Trigger the UI by sending /start to the bot
    app.add_handler(CommandHandler('start', show_menu))

    print("Bot is running. Send /start to see the UI.")
    app.run_polling()