from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes

# --- 1. The Main Menu (from before) ---
async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = "There is only 1.5% commission in bot. The lowest on market!"
    keyboard = [
        [
            InlineKeyboardButton("👤 Profile", callback_data='dummy_profile'),
            InlineKeyboardButton("🤝 Escrow menu", callback_data='dummy_escrow')
        ],
        [InlineKeyboardButton("🔍 Check User | ➕ New Deal", callback_data='dummy_check_new')],
        [InlineKeyboardButton("💬 Support team", callback_data='dummy_support')]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    # Send as a new message when the user types /start
    await update.message.reply_text(text, reply_markup=reply_markup)


# --- 2. The Profile Menu (New UI) ---
async def profile_button_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """This runs when the user clicks the 'Profile' button."""
    query = update.callback_query
    
    # Always answer the callback query to stop the loading spinner on the user's phone
    await query.answer()

    # Define the rich text exactly as shown in your screenshot
    # (Using triple quotes """ allows us to write multi-line strings easily)
    profile_text = """👤 Your Telegram Id: 7315550121
👤 First Name: Jabir

💰 Balance:
• ₮ 0
• ₿ 0.00000
• Ł 0.00

📅 Registered: 8 Jan 2026

🛡 Trust level: 🔴 Low
⭐ Rating: Too few reviews

🤝 Deals:
• ✅ Successful:      0
• 🚫 Cancelled:       0
• ⚠️ Disputes lost:   0

📈 Total Spent/Earned:
• ₮ 0
• ₿ 0.00000
• Ł 0.00"""

    # Build the new keyboard layout for the profile page
    keyboard = [
        # Row 1: Deposit and Withdraw side-by-side
        [
            InlineKeyboardButton("💰 Deposit", callback_data='dummy_deposit'),
            InlineKeyboardButton("💸 Withdraw", callback_data='dummy_withdraw')
        ],
        # Row 2: Wide button for History
        [
            InlineKeyboardButton("📁 Withdrawal History", callback_data='dummy_history')
        ],
        # Row 3: Wide button for Back
        [
            InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')
        ]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    # Instead of replying with a NEW message, we EDIT the existing one
    # This creates that smooth app-like transition in Telegram
    await query.edit_message_text(text=profile_text, reply_markup=reply_markup)


# --- 3. The Engine ---
if __name__ == '__main__':
    # Replace with your actual bot token
    app = ApplicationBuilder().token("8635496922:AAE7MVr-ZZnH3wUkjuH2GuEHiI_HtE4bEYY").build()

    # 1. Listen for /start
    app.add_handler(CommandHandler('start', show_menu))
    
    # 2. Listen for button clicks (Callback Queries)
    # The 'pattern' argument tells it to only trigger if the callback_data matches 'dummy_profile'
    app.add_handler(CallbackQueryHandler(profile_button_clicked, pattern='^dummy_profile$'))

    print("Bot is running. Send /start to see the main menu, then click Profile.")
    app.run_polling()