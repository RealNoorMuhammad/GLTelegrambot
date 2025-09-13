#!/usr/bin/env python3
"""
Telegram Bot with proxy support and better error handling
"""

import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from telegram.request import HTTPXRequest
import httpx
from config import MOCK_MARKETS, user_data, DEFAULT_SLIPPAGE, DEFAULT_GAS_MODE, DEFAULT_LANGUAGE
from bot_config import BOT_TOKEN
from keyboards import *

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

def get_user_data(user_id):
    """Get or create user data"""
    if user_id not in user_data:
        user_data[user_id] = {
            'balance': 1000.0,  # Mock balance
            'positions': [],
            'referral_code': f"REF{user_id}",
            'referrals': [],
            'slippage': DEFAULT_SLIPPAGE,
            'gas_mode': DEFAULT_GAS_MODE,
            'language': DEFAULT_LANGUAGE
        }
    return user_data[user_id]

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command with referral detection"""
    user_id = update.effective_user.id
    username = update.effective_user.username or "User"
    
    # Check for referral parameter
    referral_code = None
    if context.args:
        referral_code = context.args[0]
        # Auto-assign referrer
        if referral_code.startswith("REF"):
            user_data[user_id] = get_user_data(user_id)
            user_data[user_id]['referrer'] = referral_code
            # Add to referrer's referrals
            for uid, data in user_data.items():
                if data.get('referral_code') == referral_code:
                    data['referrals'].append(user_id)
                    break
    
    welcome_message = f"""
🚀 **Welcome to TradingBot, {username}!**

Your gateway to prediction markets and trading.

**Quick Stats:**
💰 Balance: ${get_user_data(user_id)['balance']:.2f}
🔗 Referral Code: `{get_user_data(user_id)['referral_code']}`

Choose an option below to get started:
"""
    
    if referral_code:
        welcome_message += f"\n✅ **Referral linked!** You've been referred by {referral_code}"
    
    await update.message.reply_text(
        welcome_message,
        reply_markup=get_main_menu_keyboard(),
        parse_mode='Markdown'
    )

async def search_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /search command"""
    if not context.args:
        await update.message.reply_text("Please provide a search term. Example: /search trump")
        return
    
    search_term = " ".join(context.args).lower()
    matching_markets = [market for market in MOCK_MARKETS 
                       if search_term in market['title'].lower()]
    
    if not matching_markets:
        await update.message.reply_text(f"No markets found for '{search_term}'")
        return
    
    message = f"🔍 **Search Results for '{search_term}':**\n\n"
    keyboard = []
    
    for market in matching_markets:
        message += f"**{market['title']}**\n"
        message += f"Price: {market['price']} | Volume: {market['volume']}\n\n"
        keyboard.append([InlineKeyboardButton(
            f"View {market['title'][:20]}...", 
            callback_data=f"market_detail_{market['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("⬅️ Back to Markets", callback_data="markets")])
    
    await update.message.reply_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

async def button_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle button callbacks"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id
    
    if data == "main_menu":
        await show_main_menu(query)
    elif data == "markets":
        await show_markets(query)
    elif data == "profile":
        await show_profile(query, user_id)
    elif data == "referrals":
        await show_referrals(query, user_id)
    elif data == "settings":
        await show_settings(query, user_id)
    elif data == "community":
        await show_community(query)
    elif data == "help":
        await show_help(query)
    elif data == "search_markets":
        await query.edit_message_text(
            "🔍 **Search Markets**\n\nUse /search <keyword> to find markets.\n\nExample: /search trump",
            reply_markup=get_back_keyboard(),
            parse_mode='Markdown'
        )
    elif data == "trending_markets":
        await show_trending_markets(query)
    elif data.startswith("market_detail_"):
        market_id = data.replace("market_detail_", "")
        await show_market_detail(query, market_id)
    elif data.startswith("buy_") or data.startswith("sell_"):
        action, market_id = data.split("_", 1)
        await show_order_flow(query, market_id, action)
    elif data.startswith("confirm_"):
        parts = data.split("_", 2)
        action, market_id = parts[1], parts[2]
        await confirm_order(query, market_id, action)
    elif data.startswith("slippage_"):
        await handle_slippage_setting(query, user_id, data)
    elif data.startswith("gas_"):
        await handle_gas_setting(query, user_id, data)
    elif data.startswith("lang_"):
        await handle_language_setting(query, user_id, data)
    elif data == "copy_referral":
        await copy_referral_link(query, user_id)
    elif data == "withdraw_soon":
        await query.answer("💸 Withdrawal feature coming soon!", show_alert=True)

async def show_main_menu(query):
    """Show main menu"""
    user_id = query.from_user.id
    user_data_obj = get_user_data(user_id)
    
    message = f"""
🏠 **Main Menu**

💰 Balance: ${user_data_obj['balance']:.2f}
🔗 Referral Code: `{user_data_obj['referral_code']}`

Choose an option below:
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_main_menu_keyboard(),
        parse_mode='Markdown'
    )

async def show_markets(query):
    """Show markets section"""
    message = """
📈 **Markets**

Explore prediction markets and trading opportunities.

Choose an option:
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_markets_keyboard(),
        parse_mode='Markdown'
    )

async def show_trending_markets(query):
    """Show trending markets"""
    message = "🔥 **Trending Markets**\n\n"
    keyboard = []
    
    for market in MOCK_MARKETS[:3]:  # Show top 3
        message += f"**{market['title']}**\n"
        message += f"Price: {market['price']} | Volume: {market['volume']}\n\n"
        keyboard.append([InlineKeyboardButton(
            f"View {market['title'][:20]}...", 
            callback_data=f"market_detail_{market['id']}"
        )])
    
    keyboard.append([InlineKeyboardButton("⬅️ Back", callback_data="markets")])
    
    await query.edit_message_text(
        message,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )

async def show_market_detail(query, market_id):
    """Show market detail page"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        await query.answer("Market not found", show_alert=True)
        return
    
    message = f"""
📊 **{market['title']}**

💰 **Current Price:** {market['price']}
📈 **Volume:** {market['volume']}
💧 **Liquidity:** {market['liquidity']}

Choose an action:
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_market_detail_keyboard(market_id),
        parse_mode='Markdown'
    )

async def show_order_flow(query, market_id, action):
    """Show order flow (Buy/Sell)"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        await query.answer("Market not found", show_alert=True)
        return
    
    action_emoji = "🟢" if action == "buy" else "🔴"
    action_text = "Buy" if action == "buy" else "Sell"
    
    message = f"""
{action_emoji} **{action_text} Order**

**Market:** {market['title']}
**Price:** {market['price']}

**Order Details:**
• Amount: $100.00 (mock)
• Slippage: 10%
• Gas Mode: Fast

Click confirm to place your order:
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_order_confirmation_keyboard(market_id, action),
        parse_mode='Markdown'
    )

async def confirm_order(query, market_id, action):
    """Confirm and execute order"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        await query.answer("Market not found", show_alert=True)
        return
    
    action_text = "Buy" if action == "buy" else "Sell"
    
    # Mock order execution
    user_id = query.from_user.id
    user_data_obj = get_user_data(user_id)
    
    # Add to positions (mock)
    user_data_obj['positions'].append({
        'market_id': market_id,
        'action': action,
        'amount': 100.0,
        'price': market['price']
    })
    
    success_message = f"""
✅ **Order Executed Successfully!**

**{action_text} Order Completed:**
• Market: {market['title']}
• Amount: $100.00
• Price: {market['price']}
• Order ID: #{user_id}{len(user_data_obj['positions'])}

Your order has been placed and will be processed shortly.
"""
    
    await query.edit_message_text(
        success_message,
        reply_markup=get_back_keyboard(),
        parse_mode='Markdown'
    )

async def show_profile(query, user_id):
    """Show profile section"""
    user_data_obj = get_user_data(user_id)
    
    # Format positions
    positions_text = ""
    if user_data_obj['positions']:
        for i, pos in enumerate(user_data_obj['positions'][-3:], 1):  # Show last 3
            market = next((m for m in MOCK_MARKETS if m['id'] == pos['market_id']), {})
            positions_text += f"{i}. {market.get('title', 'Unknown')} - {pos['action'].upper()}\n"
    else:
        positions_text = "No open positions"
    
    message = f"""
👤 **Profile**

💰 **Wallet Balance:** ${user_data_obj['balance']:.2f}

📊 **Open Positions:**
{positions_text}

🔗 **Referral Stats:**
• Your Code: `{user_data_obj['referral_code']}`
• Referrals: {len(user_data_obj['referrals'])}
• Rewards: ${len(user_data_obj['referrals']) * 10:.2f}
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_profile_keyboard(),
        parse_mode='Markdown'
    )

async def show_referrals(query, user_id):
    """Show referrals section"""
    user_data_obj = get_user_data(user_id)
    
    # Create mock referral tree
    tree_text = f"🌳 **Referral Tree**\n\n"
    tree_text += f"👤 You ({user_data_obj['referral_code']})\n"
    
    for i, ref_id in enumerate(user_data_obj['referrals'][:5], 1):  # Show max 5
        tree_text += f"├── 👤 Level 1 Referral #{ref_id}\n"
        # Mock level 2 referrals
        if i <= 2:
            tree_text += f"    ├── 👤 Level 2 Referral #{ref_id}01\n"
            tree_text += f"    └── 👤 Level 2 Referral #{ref_id}02\n"
    
    if len(user_data_obj['referrals']) > 5:
        tree_text += f"... and {len(user_data_obj['referrals']) - 5} more\n"
    
    message = f"""
🔗 **Referrals**

**Your Referral Link:**
`https://t.me/Polymarketsolanabot?start={user_data_obj['referral_code']}`

**Stats:**
• Total Referrals: {len(user_data_obj['referrals'])}
• Level 1: {len(user_data_obj['referrals'])}
• Level 2: {len(user_data_obj['referrals']) * 2}
• Total Rewards: ${len(user_data_obj['referrals']) * 15:.2f}

{tree_text}
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_referrals_keyboard(),
        parse_mode='Markdown'
    )

async def copy_referral_link(query, user_id):
    """Copy referral link to clipboard"""
    user_data_obj = get_user_data(user_id)
    referral_link = f"https://t.me/Polymarketsolanabot?start={user_data_obj['referral_code']}"
    
    await query.answer(f"Referral link copied! Share: {referral_link}", show_alert=True)

async def show_settings(query, user_id):
    """Show settings section"""
    user_data_obj = get_user_data(user_id)
    
    message = f"""
⚙️ **Settings**

**Current Configuration:**
• Slippage: {user_data_obj['slippage']}%
• Gas Mode: {user_data_obj['gas_mode']}
• Language: {user_data_obj['language']}

Choose a setting to modify:
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_settings_keyboard(),
        parse_mode='Markdown'
    )

async def handle_slippage_setting(query, user_id, data):
    """Handle slippage setting changes"""
    slippage = data.replace("slippage_", "")
    
    if slippage == "custom":
        await query.answer("Custom slippage coming soon!", show_alert=True)
        return
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['slippage'] = int(slippage)
    
    await query.answer(f"Slippage set to {slippage}%", show_alert=True)
    await show_settings(query, user_id)

async def handle_gas_setting(query, user_id, data):
    """Handle gas mode setting changes"""
    gas_mode = data.replace("gas_", "").title()
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['gas_mode'] = gas_mode
    
    await query.answer(f"Gas mode set to {gas_mode}", show_alert=True)
    await show_settings(query, user_id)

async def handle_language_setting(query, user_id, data):
    """Handle language setting changes"""
    lang_code = data.replace("lang_", "").upper()
    lang_names = {"EN": "English", "ES": "Español", "FR": "Français", "DE": "Deutsch"}
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['language'] = lang_code
    
    await query.answer(f"Language set to {lang_names.get(lang_code, lang_code)}", show_alert=True)
    await show_settings(query, user_id)

async def show_community(query):
    """Show community section"""
    message = """
👥 **Community**

Join our community to stay updated and connect with other traders!

**What you'll get:**
• Latest market updates
• Trading tips and strategies
• Community discussions
• Early access to new features
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_community_keyboard(),
        parse_mode='Markdown'
    )

async def show_help(query):
    """Show help section"""
    message = """
❓ **Help & FAQ**

**How to Trade:**
1. Go to Markets section
2. Search or browse available markets
3. Click on a market to view details
4. Choose Buy or Sell
5. Confirm your order

**What are Referrals?**
Earn rewards by referring friends! Each referral earns you $10, and you get 20% of their trading fees.

**How do I withdraw?**
Withdrawal feature is coming soon! Keep your funds safe in the meantime.

**Need more help?**
Check out our comprehensive documentation.
"""
    
    await query.edit_message_text(
        message,
        reply_markup=get_help_keyboard(),
        parse_mode='Markdown'
    )

def main():
    """Start the bot with better error handling"""
    if not BOT_TOKEN or BOT_TOKEN == "your_bot_token_here":
        print("❌ Error: Bot token not configured!")
        return
    
    try:
        # Create custom request with longer timeout
        request = HTTPXRequest(
            connection_pool_size=8,
            read_timeout=30,
            write_timeout=30,
            connect_timeout=30,
            pool_timeout=30
        )
        
        # Create application with custom request
        application = Application.builder().token(BOT_TOKEN).request(request).build()
        
        # Add handlers
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("search", search_command))
        application.add_handler(CallbackQueryHandler(button_callback))
        
        # Start the bot
        print("🚀 Bot is starting...")
        print("✅ Bot is now running! Find it at: https://t.me/Polymarketsolanabot")
        print("📱 Send /start to begin using the bot")
        application.run_polling(allowed_updates=Update.ALL_TYPES)
        
    except Exception as e:
        print(f"❌ Error starting bot: {e}")
        print("\n🔧 Possible solutions:")
        print("1. Check your internet connection")
        print("2. Try using a VPN if Telegram is blocked in your region")
        print("3. Check if your firewall is blocking the connection")
        print("4. Try running the mock bot instead: python mock_bot.py")

if __name__ == '__main__':
    main()
