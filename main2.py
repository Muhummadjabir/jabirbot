from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
import datetime # <-- NEW: We need this to get the current date

# ==========================================
# 1. HELPER FUNCTIONS (The UI Builders)
# ==========================================

def get_main_menu_ui():
    text = "There is only 1.5% commission in bot. The lowest on market!"
    keyboard = [
        [
            InlineKeyboardButton("👤 Profile", callback_data='dummy_profile'),
            InlineKeyboardButton("🤝 Escrow menu", callback_data='dummy_escrow')
        ],
        [InlineKeyboardButton("🔍 Check User | ➕ New Deal", callback_data='dummy_check_new')],
        [InlineKeyboardButton("💬 Support team", callback_data='dummy_support')]
    ]
    return text, InlineKeyboardMarkup(keyboard)

# --- NEW: We now pass the 'user' object into this function ---
def get_profile_ui(user):
    """Builds the profile menu text and keyboard using dynamic user data."""
    
    user_id = user.id
    first_name = user.first_name
    
    # Format today's date (e.g., "19 Apr 2026")
    today_date = datetime.datetime.now().strftime("%d %b %Y")

    # Notice the 'f' before the triple quotes! This makes it an f-string.
    text = f"""👤 Your Telegram Id: {user_id}
👤 First Name: {first_name}

💰 Balance:
• ₮ 0
• ₿ 0.00000
• Ł 0.00

📅 Registered: {today_date}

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
    
    keyboard = [
        [
            InlineKeyboardButton("💰 Deposit", callback_data='dummy_deposit'),
            InlineKeyboardButton("💸 Withdraw", callback_data='dummy_withdraw')
        ],
        [InlineKeyboardButton("📁 Withdrawal History", callback_data='dummy_history')],
        [InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')] 
    ]
    return text, InlineKeyboardMarkup(keyboard)

def get_escrow_ui():
    text = "Escrow menu:"
    keyboard = [
        [InlineKeyboardButton("➕ New Deal", callback_data='dummy_new_deal')],
        [
            InlineKeyboardButton("⏳ Pending | 0", callback_data='dummy_pending'), 
            InlineKeyboardButton("🤝 Active | 0", callback_data='dummy_active')
        ],
        [
            InlineKeyboardButton("⚖️ Disputes | 0", callback_data='dummy_disputes'), 
            InlineKeyboardButton("📁 History", callback_data='dummy_escrow_history')
        ],
        [InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')]
    ]
    return text, InlineKeyboardMarkup(keyboard)


# ==========================================
# 2. MAIN MENU & ROOT HANDLERS
# ==========================================

async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text, reply_markup = get_main_menu_ui()
    await update.message.reply_text(text, reply_markup=reply_markup)

async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text, reply_markup = get_main_menu_ui()
    await query.edit_message_text(text=text, reply_markup=reply_markup)


# ==========================================
# 3. PROFILE & FINANCIAL SCREENS
# ==========================================

async def profile_button_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    
    # --- NEW: We grab the user object and pass it to our helper function ---
    user = update.effective_user
    text, reply_markup = get_profile_ui(user)
    
    await query.edit_message_text(text=text, reply_markup=reply_markup)

async def withdraw_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "💸 Insufficient Balance\n\nYou don't have sufficient balance in any currency for withdrawal.\n\nMinimum amounts:\n• ₮ 70\n• ₿ 0.0005\n• Ł 0.5\n\nPlease deposit funds to your account before attempting a withdrawal."
    
    # --- NEW: Withdraw screen needs the user object too, to keep the buttons matching! ---
    _, reply_markup = get_profile_ui(update.effective_user) 
    
    await query.edit_message_text(text=text, reply_markup=reply_markup)

async def history_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "📁 Your Withdrawal History (Page 1/1)\n\nYou have no withdrawal history yet."
    keyboard = [[InlineKeyboardButton("⬅️ Back to Profile", callback_data='dummy_profile')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def deposit_menu_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    keyboard = [
        [InlineKeyboardButton("₮ USDT (TRC-20)", callback_data='deposit_usdt')],
        [InlineKeyboardButton("₿ Bitcoin (BTC)", callback_data='deposit_btc')],
        [InlineKeyboardButton("Ł Litecoin (LTC)", callback_data='deposit_ltc')],
        [InlineKeyboardButton("🚫 Cancel", callback_data='dummy_profile')] 
    ]
    await query.edit_message_text(text="💰 Deposit currency:", reply_markup=InlineKeyboardMarkup(keyboard))

async def crypto_deposit_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.data == 'deposit_btc':
        text = "💰 ₿ Deposit\n\nAddress:\n`bc1qhgjdtdctzgwm8r4gg3sgrwuxfxn6nutfj7guja`\n\n💸 Deposit fee: 2% will be held\n⚠️ Bitcoin network"
        keyboard = [[InlineKeyboardButton("🔍 View Address", url='https://mempool.space/')], [InlineKeyboardButton("⬅️ Back", callback_data='dummy_deposit')]]
    elif query.data == 'deposit_ltc':
        text = "💰 Ł Deposit\n\nAddress:\n`ltc1qr7mu8ysvxnlyjv7gv09e854kwxtzcdswe6gqrg`\n\n💸 Deposit fee: 2% will be held\n⚠️ Litecoin network"
        keyboard = [[InlineKeyboardButton("🔍 View Address", url='https://blockchair.com/litecoin')], [InlineKeyboardButton("⬅️ Back", callback_data='dummy_deposit')]]
    elif query.data == 'deposit_usdt':
        text = "💵 USDT Deposit (Crypto Pay)\n\nEnter the amount in USDT to deposit (min 45, max 10000).\n\nProvider fee (3%): included in invoice (paid to CryptoPay).\nPlatform deposit fee (2%): deducted from credited amount.\nExample: deposit 100 USDT → pay 103.10 USDT → receive 98 USDT.\n\nSend /cancel to abort."
        keyboard = [[InlineKeyboardButton("🚫 Cancel", callback_data='dummy_deposit')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')


# ==========================================
# 4. ESCROW SCREENS
# ==========================================

async def escrow_menu_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text, reply_markup = get_escrow_ui()
    await query.edit_message_text(text=text, reply_markup=reply_markup)

async def new_deal_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "Enter the Telegram username of the seller:\n\nYou can use one of these formats:\n• @username\n• https://t.me/username\n• username"
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data='dummy_escrow')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def pending_deals_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "⏳ Pending confirmation (Page 1/1)"
    keyboard = [[InlineKeyboardButton("⬅️ Back to Escrow Menu", callback_data='dummy_escrow')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def active_deals_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "🤝 Active deals (Page 1/1)"
    keyboard = [[InlineKeyboardButton("⬅️ Back to Escrow Menu", callback_data='dummy_escrow')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def disputes_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "⚖️ Deals in Dispute (Page 1/1)"
    keyboard = [[InlineKeyboardButton("⬅️ Back to Escrow Menu", callback_data='dummy_escrow')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def completed_deals_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "📁 Completed deals (Page 1/1)"
    keyboard = [[InlineKeyboardButton("⬅️ Back to Escrow Menu", callback_data='dummy_escrow')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))


# ==========================================
# 5. OTHER MENUS (Check, Support)
# ==========================================

async def check_user_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "🔍 Check User\n\nPlease send me one of the following:\n\n• @username - Telegram username\n• https://t.me/username - Telegram profile link\n• username - Just the username without @"
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def support_team_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "Our support team:\n@kenneth_pit\n@Clim_js\n@badkaty1\n@waarak6\n@LVance\n@Fck93"
    keyboard = [
        [InlineKeyboardButton("💬 Contact Support ↗️", url='https://t.me/Telegram')], 
        [InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')]
    ]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))


# ==========================================
# 6. ENGINE & ROUTING
# ==========================================
if __name__ == '__main__':
    app = ApplicationBuilder().token("8635496922:AAE7MVr-ZZnH3wUkjuH2GuEHiI_HtE4bEYY").build()

    app.add_handler(CommandHandler('start', show_menu))
    
    # Top Level Menus
    app.add_handler(CallbackQueryHandler(back_to_main, pattern='^dummy_back_to_main$'))
    app.add_handler(CallbackQueryHandler(escrow_menu_clicked, pattern='^dummy_escrow$'))
    app.add_handler(CallbackQueryHandler(check_user_clicked, pattern='^dummy_check_new$'))
    app.add_handler(CallbackQueryHandler(support_team_clicked, pattern='^dummy_support$'))
    
    # Profile & Financial
    app.add_handler(CallbackQueryHandler(profile_button_clicked, pattern='^dummy_profile$'))
    app.add_handler(CallbackQueryHandler(deposit_menu_clicked, pattern='^dummy_deposit$'))
    app.add_handler(CallbackQueryHandler(withdraw_clicked, pattern='^dummy_withdraw$'))
    app.add_handler(CallbackQueryHandler(history_clicked, pattern='^dummy_history$'))
    app.add_handler(CallbackQueryHandler(crypto_deposit_clicked, pattern='^deposit_'))

    # Escrow Sub-Menus
    app.add_handler(CallbackQueryHandler(new_deal_clicked, pattern='^dummy_new_deal$'))
    app.add_handler(CallbackQueryHandler(pending_deals_clicked, pattern='^dummy_pending$'))
    app.add_handler(CallbackQueryHandler(active_deals_clicked, pattern='^dummy_active$'))
    app.add_handler(CallbackQueryHandler(disputes_clicked, pattern='^dummy_disputes$'))
    app.add_handler(CallbackQueryHandler(completed_deals_clicked, pattern='^dummy_escrow_history$'))

    print("Bot is running. Profile now fetches real user info!")
    app.run_polling()