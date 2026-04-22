import sqlite3
import datetime
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    ApplicationBuilder, 
    CommandHandler, 
    CallbackQueryHandler, 
    MessageHandler, 
    filters, 
    ContextTypes
)

# ==========================================
# 0. DATABASE SETUP & SYNC LOGIC
# ==========================================
def setup_database():
    """Creates the database schema if it doesn't exist."""
    conn = sqlite3.connect('escrow_bot.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            registered_date TEXT,
            trust_level TEXT DEFAULT '🔴 Low',
            rating TEXT DEFAULT 'Too few reviews',
            deals_success INTEGER DEFAULT 0
        )
    ''')
    
    # Dummy user to test the search feature
    cursor.execute('''
        INSERT OR IGNORE INTO users (user_id, username, first_name, registered_date, trust_level, rating, deals_success)
        VALUES (999888777, 'Clim_js', 'Clim', '1 Jan 2025', '🟢 High', '⭐⭐⭐⭐⭐ 5.0', 142)
    ''')
    
    conn.commit()
    conn.close()

def sync_user_to_db(user):
    """Automatically saves a new user or updates an existing user's data."""
    conn = sqlite3.connect('escrow_bot.db')
    cursor = conn.cursor()
    
    today_date = datetime.datetime.now().strftime("%d %b %Y")
    
    cursor.execute('''
        INSERT INTO users (user_id, username, first_name, registered_date)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(user_id) DO UPDATE SET 
            username=excluded.username,
            first_name=excluded.first_name
    ''', (user.id, user.username, user.first_name, today_date))
    
    conn.commit()
    conn.close()

setup_database()


# ==========================================
# 1. STATE TRACKER & SEARCH LOGIC
# ==========================================
USER_STATES = {}

def search_user_in_db(raw_input):
    """Cleans the input and checks the database for the user."""
    clean_username = raw_input.replace('https://t.me/', '').replace('@', '').strip()
    
    conn = sqlite3.connect('escrow_bot.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (clean_username,))
    user = cursor.fetchone()
    conn.close()
    
    return user


# ==========================================
# 2. HELPER FUNCTIONS (The UI Builders)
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

def get_profile_ui(user):
    user_id = user.id
    
    conn = sqlite3.connect('escrow_bot.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    db_user = cursor.fetchone()
    conn.close()

    if not db_user:
        sync_user_to_db(user)
        first_name = user.first_name
        reg_date = datetime.datetime.now().strftime("%d %b %Y")
        trust = '🔴 Low'
        rating = 'Too few reviews'
        deals = 0
    else:
        _, _, first_name, reg_date, trust, rating, deals = db_user

    text = f"""👤 Your Telegram Id: {user_id}
👤 First Name: {first_name}

💰 Balance:
• ₮ 0
• ₿ 0.00000
• Ł 0.00

📅 Registered: {reg_date}

🛡 Trust level: {trust}
⭐ Rating: {rating}

🤝 Deals:
• ✅ Successful:      {deals}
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
# 3. MAIN MENU & ROOT HANDLERS
# ==========================================
async def show_menu(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    sync_user_to_db(update.effective_user)
    text, reply_markup = get_main_menu_ui()
    await update.message.reply_text(text, reply_markup=reply_markup)

async def back_to_main(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    USER_STATES.pop(update.effective_user.id, None)
    text, reply_markup = get_main_menu_ui()
    await query.edit_message_text(text=text, reply_markup=reply_markup)


# ==========================================
# 4. PROFILE & FINANCIAL SCREENS
# ==========================================
async def profile_button_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text, reply_markup = get_profile_ui(update.effective_user)
    await query.edit_message_text(text=text, reply_markup=reply_markup)

async def withdraw_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "💸 Insufficient Balance\n\nYou don't have sufficient balance in any currency for withdrawal.\n\nMinimum amounts:\n• ₮ 70\n• ₿ 0.0005\n• Ł 0.5\n\nPlease deposit funds to your account before attempting a withdrawal."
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
        text = "💰 ₿ Deposit\n\nAddress:\n`bc1q2ty4m5vesxpxm3njmfmvqyw63suz3lmj25jj3u`\n\n💸 Deposit fee: 2% will be held\n⚠️ Bitcoin network"
        keyboard = [[InlineKeyboardButton("🔍 View Address", url='https://mempool.space/')], [InlineKeyboardButton("⬅️ Back", callback_data='dummy_deposit')]]
    elif query.data == 'deposit_ltc':
        text = "💰 Ł Deposit\n\nAddress:\n`Lhs6AqaatpiHesc7WJfwMivG5tCxr1musC`\n\n💸 Deposit fee: 2% will be held\n⚠️ Litecoin network"
        keyboard = [[InlineKeyboardButton("🔍 View Address", url='https://blockchair.com/litecoin')], [InlineKeyboardButton("⬅️ Back", callback_data='dummy_deposit')]]
    elif query.data == 'deposit_usdt':
        text = "💵 USDT Deposit (Crypto Pay)\n\nEnter the amount in USDT to deposit (min 45, max 10000).\n\nProvider fee (3%): included in invoice (paid to CryptoPay).\nPlatform deposit fee (2%): deducted from credited amount.\nExample: deposit 100 USDT → pay 103.10 USDT → receive 98 USDT.\n\nSend /cancel to abort."
        keyboard = [[InlineKeyboardButton("🚫 Cancel", callback_data='dummy_deposit')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode='Markdown')


# ==========================================
# 5. ESCROW SCREENS
# ==========================================
async def escrow_menu_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text, reply_markup = get_escrow_ui()
    await query.edit_message_text(text=text, reply_markup=reply_markup)

async def new_deal_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user_id = update.effective_user.id
    await query.answer()
    USER_STATES[user_id] = 'searching_user'
    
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
# 6. OTHER MENUS & TEXT HANDLER
# ==========================================
async def support_team_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    text = "Our support team:\n@veezee001\n@officiaZacheryDereniowski\n@jimmydona1dson"
    keyboard = [
        [InlineKeyboardButton("💬 Contact Support ↗️", url='https://t.me/Telegram')], 
        [InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')]
    ]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def check_user_clicked(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    user_id = update.effective_user.id
    await query.answer()
    USER_STATES[user_id] = 'searching_user'

    text = """🔍 Check User\n\nPlease send me one of the following:\n\n• @username - Telegram username\n• https://t.me/username - Telegram profile link\n• username - Just the username without @"""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data='dummy_back_to_main')]]
    await query.edit_message_text(text=text, reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_text_input(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Triggers whenever the user types normal text."""
    user_id = update.effective_user.id
    text_input = update.message.text

    if USER_STATES.get(user_id) == 'searching_user':
        
        found_user = search_user_in_db(text_input)
        
        if found_user:
            db_id, db_username, db_first, db_reg, db_trust, db_rating, db_deals = found_user
            
            # --- 🎨 NEW: Updated UI to perfectly match your requested layout ---
            profile_text = f"""👤 Telegram Id: {db_id}
👤 First Name: {db_first}
👤 Username: @{db_username}

📅 Registered: {db_reg}

🛡 Trust level: {db_trust}
⭐ Rating: {db_rating}

🤝 Deals:
• ✅ Successful:      {db_deals}
• 🚫 Cancelled:       0
• ⚠️ Disputes lost:   0

📈 Total Spent/Earned:
• ₮ 0
• ₿ 0.00000
• Ł 0.00"""


            # Adjusted the buttons to match the standard escrow bot look
            keyboard = [
                [InlineKeyboardButton("🤝 Create Deal", callback_data=f'dummy_create_deal')],
                [InlineKeyboardButton("⬅️ Back", callback_data='dummy_check_new')]
            ]
            
            await update.message.reply_text(text=profile_text, reply_markup=InlineKeyboardMarkup(keyboard))
            USER_STATES.pop(user_id, None)
            
        else:
            error_text = f"❌ User '{text_input}' not found.\n\nPlease check the spelling or make sure they have started the bot, then send the username again."
            keyboard = [[InlineKeyboardButton("⬅️ Cancel Search", callback_data='dummy_back_to_main')]]
            await update.message.reply_text(text=error_text, reply_markup=InlineKeyboardMarkup(keyboard))


# ==========================================
# 7. ENGINE & ROUTING
# ==========================================
if __name__ == '__main__':
    # REPLACE WITH YOUR ACTUAL BOT TOKEN
    app = ApplicationBuilder().token("8635496922:AAE7MVr-ZZnH3wUkjuH2GuEHiI_HtE4bEYY").build()

    app.add_handler(CommandHandler('start', show_menu))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text_input))
    
    app.add_handler(CallbackQueryHandler(back_to_main, pattern='^dummy_back_to_main$'))
    app.add_handler(CallbackQueryHandler(escrow_menu_clicked, pattern='^dummy_escrow$'))
    app.add_handler(CallbackQueryHandler(check_user_clicked, pattern='^dummy_check_new$'))
    app.add_handler(CallbackQueryHandler(support_team_clicked, pattern='^dummy_support$'))
    
    app.add_handler(CallbackQueryHandler(profile_button_clicked, pattern='^dummy_profile$'))
    app.add_handler(CallbackQueryHandler(deposit_menu_clicked, pattern='^dummy_deposit$'))
    app.add_handler(CallbackQueryHandler(withdraw_clicked, pattern='^dummy_withdraw$'))
    app.add_handler(CallbackQueryHandler(history_clicked, pattern='^dummy_history$'))
    app.add_handler(CallbackQueryHandler(crypto_deposit_clicked, pattern='^deposit_'))

    app.add_handler(CallbackQueryHandler(new_deal_clicked, pattern='^dummy_new_deal$'))
    app.add_handler(CallbackQueryHandler(pending_deals_clicked, pattern='^dummy_pending$'))
    app.add_handler(CallbackQueryHandler(active_deals_clicked, pattern='^dummy_active$'))
    app.add_handler(CallbackQueryHandler(disputes_clicked, pattern='^dummy_disputes$'))
    app.add_handler(CallbackQueryHandler(completed_deals_clicked, pattern='^dummy_escrow_history$'))

    print("Bot is running. Search UI has been updated!")
    app.run_polling()