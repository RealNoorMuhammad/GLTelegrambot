#!/usr/bin/env python3
"""
Working Telegram Bot with multiple fallback options
"""

import requests
import json
import time
import threading
from config import MOCK_MARKETS, user_data, DEFAULT_SLIPPAGE, DEFAULT_GAS_MODE, DEFAULT_LANGUAGE
from keyboards import *

# Bot configuration
BOT_TOKEN = "7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E"
BOT_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
BOT_USERNAME = "Polymarketsolanabot"

def get_user_data(user_id):
    """Get or create user data"""
    if user_id not in user_data:
        user_data[user_id] = {
            'balance': 1000.0,
            'positions': [],
            'referral_code': f"REF{user_id}",
            'referrals': [],
            'slippage': DEFAULT_SLIPPAGE,
            'gas_mode': DEFAULT_GAS_MODE,
            'language': DEFAULT_LANGUAGE
        }
    return user_data[user_id]

def send_message(chat_id, text, reply_markup=None, parse_mode='Markdown'):
    """Send message using Telegram API with retry logic"""
    url = f"{BOT_URL}/sendMessage"
    data = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': parse_mode
    }
    
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    
    # Try multiple times with different approaches
    for attempt in range(3):
        try:
            # Try with different timeout settings
            timeout = 5 + (attempt * 5)  # 5, 10, 15 seconds
            
            response = requests.post(url, data=data, timeout=timeout)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ HTTP Error {response.status_code}: {response.text}")
                
        except requests.exceptions.Timeout:
            print(f"⏰ Timeout on attempt {attempt + 1}")
        except requests.exceptions.ConnectionError:
            print(f"🌐 Connection error on attempt {attempt + 1}")
        except Exception as e:
            print(f"❌ Error on attempt {attempt + 1}: {e}")
        
        if attempt < 2:  # Don't sleep on last attempt
            time.sleep(2)
    
    return None

def edit_message_text(chat_id, message_id, text, reply_markup=None, parse_mode='Markdown'):
    """Edit message using Telegram API with retry logic"""
    url = f"{BOT_URL}/editMessageText"
    data = {
        'chat_id': chat_id,
        'message_id': message_id,
        'text': text,
        'parse_mode': parse_mode
    }
    
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    
    for attempt in range(3):
        try:
            timeout = 5 + (attempt * 5)
            response = requests.post(url, data=data, timeout=timeout)
            
            if response.status_code == 200:
                return response.json()
                
        except Exception as e:
            print(f"❌ Edit error on attempt {attempt + 1}: {e}")
            if attempt < 2:
                time.sleep(2)
    
    return None

def answer_callback_query(callback_query_id, text=None, show_alert=False):
    """Answer callback query using Telegram API"""
    url = f"{BOT_URL}/answerCallbackQuery"
    data = {
        'callback_query_id': callback_query_id,
        'show_alert': show_alert
    }
    
    if text:
        data['text'] = text
    
    try:
        response = requests.post(url, data=data, timeout=10)
        return response.json()
    except Exception as e:
        print(f"❌ Callback error: {e}")
        return None

def get_updates(offset=None):
    """Get updates from Telegram API with better error handling"""
    url = f"{BOT_URL}/getUpdates"
    params = {'timeout': 20}  # Reduced timeout
    
    if offset:
        params['offset'] = offset
    
    try:
        response = requests.get(url, params=params, timeout=25)
        return response.json()
    except Exception as e:
        print(f"❌ Get updates error: {e}")
        return None

def handle_start_command(chat_id, user_id, username, args=None):
    """Handle /start command"""
    referral_code = None
    if args:
        referral_code = args[0]
        if referral_code.startswith("REF"):
            user_data[user_id] = get_user_data(user_id)
            user_data[user_id]['referrer'] = referral_code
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
    
    keyboard = get_main_menu_keyboard()
    return send_message(chat_id, welcome_message, keyboard)

def handle_search_command(chat_id, args):
    """Handle /search command"""
    if not args:
        return send_message(chat_id, "Please provide a search term. Example: /search trump")
    
    search_term = " ".join(args).lower()
    matching_markets = [market for market in MOCK_MARKETS 
                       if search_term in market['title'].lower()]
    
    if not matching_markets:
        return send_message(chat_id, f"No markets found for '{search_term}'")
    
    message = f"🔍 **Search Results for '{search_term}':**\n\n"
    keyboard = []
    
    for market in matching_markets:
        message += f"**{market['title']}**\n"
        message += f"Price: {market['price']} | Volume: {market['volume']}\n\n"
        keyboard.append([{
            "text": f"View {market['title'][:20]}...",
            "callback_data": f"market_detail_{market['id']}"
        }])
    
    keyboard.append([{
        "text": "⬅️ Back to Markets",
        "callback_data": "markets"
    }])
    
    return send_message(chat_id, message, {"inline_keyboard": keyboard})

def handle_callback_query(chat_id, message_id, callback_data, user_id, username):
    """Handle callback queries"""
    data = callback_data
    
    if data == "main_menu":
        return handle_main_menu(chat_id, message_id, user_id)
    elif data == "markets":
        return handle_markets(chat_id, message_id)
    elif data == "profile":
        return handle_profile(chat_id, message_id, user_id)
    elif data == "referrals":
        return handle_referrals(chat_id, message_id, user_id)
    elif data == "settings":
        return handle_settings(chat_id, message_id, user_id)
    elif data == "community":
        return handle_community(chat_id, message_id)
    elif data == "help":
        return handle_help(chat_id, message_id)
    elif data == "search_markets":
        return handle_search_markets(chat_id, message_id)
    elif data == "trending_markets":
        return handle_trending_markets(chat_id, message_id)
    elif data.startswith("market_detail_"):
        market_id = data.replace("market_detail_", "")
        return handle_market_detail(chat_id, message_id, market_id)
    elif data.startswith("buy_") or data.startswith("sell_"):
        action, market_id = data.split("_", 1)
        return handle_order_flow(chat_id, message_id, market_id, action)
    elif data.startswith("confirm_"):
        parts = data.split("_", 2)
        action, market_id = parts[1], parts[2]
        return handle_confirm_order(chat_id, message_id, market_id, action)
    elif data.startswith("slippage_"):
        return handle_slippage_setting(chat_id, message_id, user_id, data)
    elif data.startswith("gas_"):
        return handle_gas_setting(chat_id, message_id, user_id, data)
    elif data.startswith("lang_"):
        return handle_language_setting(chat_id, message_id, user_id, data)
    elif data == "copy_referral":
        return handle_copy_referral(chat_id, user_id)
    elif data == "withdraw_soon":
        return answer_callback_query("withdraw_soon", "💸 Withdrawal feature coming soon!", True)

def handle_main_menu(chat_id, message_id, user_id):
    """Handle main menu"""
    user_data_obj = get_user_data(user_id)
    
    message = f"""
🏠 **Main Menu**

💰 Balance: ${user_data_obj['balance']:.2f}
🔗 Referral Code: `{user_data_obj['referral_code']}`

Choose an option below:
"""
    
    keyboard = get_main_menu_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_markets(chat_id, message_id):
    """Handle markets section"""
    message = """
📈 **Markets**

Explore prediction markets and trading opportunities.

Choose an option:
"""
    
    keyboard = get_markets_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_profile(chat_id, message_id, user_id):
    """Handle profile section"""
    user_data_obj = get_user_data(user_id)
    
    positions_text = ""
    if user_data_obj['positions']:
        for i, pos in enumerate(user_data_obj['positions'][-3:], 1):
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
    
    keyboard = get_profile_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_referrals(chat_id, message_id, user_id):
    """Handle referrals section"""
    user_data_obj = get_user_data(user_id)
    
    tree_text = f"🌳 **Referral Tree**\n\n"
    tree_text += f"👤 You ({user_data_obj['referral_code']})\n"
    
    for i, ref_id in enumerate(user_data_obj['referrals'][:5], 1):
        tree_text += f"├── 👤 Level 1 Referral #{ref_id}\n"
        if i <= 2:
            tree_text += f"    ├── 👤 Level 2 Referral #{ref_id}01\n"
            tree_text += f"    └── 👤 Level 2 Referral #{ref_id}02\n"
    
    if len(user_data_obj['referrals']) > 5:
        tree_text += f"... and {len(user_data_obj['referrals']) - 5} more\n"
    
    message = f"""
🔗 **Referrals**

**Your Referral Link:**
`https://t.me/{BOT_USERNAME}?start={user_data_obj['referral_code']}`

**Stats:**
• Total Referrals: {len(user_data_obj['referrals'])}
• Level 1: {len(user_data_obj['referrals'])}
• Level 2: {len(user_data_obj['referrals']) * 2}
• Total Rewards: ${len(user_data_obj['referrals']) * 15:.2f}

{tree_text}
"""
    
    keyboard = get_referrals_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_settings(chat_id, message_id, user_id):
    """Handle settings section"""
    user_data_obj = get_user_data(user_id)
    
    message = f"""
⚙️ **Settings**

**Current Configuration:**
• Slippage: {user_data_obj['slippage']}%
• Gas Mode: {user_data_obj['gas_mode']}
• Language: {user_data_obj['language']}

Choose a setting to modify:
"""
    
    keyboard = get_settings_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_community(chat_id, message_id):
    """Handle community section"""
    message = """
👥 **Community**

Join our community to stay updated and connect with other traders!

**What you'll get:**
• Latest market updates
• Trading tips and strategies
• Community discussions
• Early access to new features
"""
    
    keyboard = get_community_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_help(chat_id, message_id):
    """Handle help section"""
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
    
    keyboard = get_help_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_search_markets(chat_id, message_id):
    """Handle search markets"""
    message = """
🔍 **Search Markets**

Use /search <keyword> to find markets.

Example: /search trump
"""
    
    keyboard = get_back_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_trending_markets(chat_id, message_id):
    """Handle trending markets"""
    message = "🔥 **Trending Markets**\n\n"
    keyboard = []
    
    for market in MOCK_MARKETS[:3]:
        message += f"**{market['title']}**\n"
        message += f"Price: {market['price']} | Volume: {market['volume']}\n\n"
        keyboard.append([{
            "text": f"View {market['title'][:20]}...",
            "callback_data": f"market_detail_{market['id']}"
        }])
    
    keyboard.append([{
        "text": "⬅️ Back",
        "callback_data": "markets"
    }])
    
    return edit_message_text(chat_id, message_id, message, {"inline_keyboard": keyboard})

def handle_market_detail(chat_id, message_id, market_id):
    """Handle market detail"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        return answer_callback_query("market_not_found", "Market not found", True)
    
    message = f"""
📊 **{market['title']}**

💰 **Current Price:** {market['price']}
📈 **Volume:** {market['volume']}
💧 **Liquidity:** {market['liquidity']}

Choose an action:
"""
    
    keyboard = get_market_detail_keyboard(market_id)
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_order_flow(chat_id, message_id, market_id, action):
    """Handle order flow"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        return answer_callback_query("market_not_found", "Market not found", True)
    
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
    
    keyboard = get_order_confirmation_keyboard(market_id, action)
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_confirm_order(chat_id, message_id, market_id, action):
    """Handle order confirmation"""
    market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
    if not market:
        return answer_callback_query("market_not_found", "Market not found", True)
    
    action_text = "Buy" if action == "buy" else "Sell"
    
    success_message = f"""
✅ **Order Executed Successfully!**

**{action_text} Order Completed:**
• Market: {market['title']}
• Amount: $100.00
• Price: {market['price']}
• Order ID: #{chat_id}{int(time.time())}

Your order has been placed and will be processed shortly.
"""
    
    keyboard = get_back_keyboard()
    return edit_message_text(chat_id, message_id, success_message, keyboard)

def handle_slippage_setting(chat_id, message_id, user_id, data):
    """Handle slippage setting"""
    slippage = data.replace("slippage_", "")
    
    if slippage == "custom":
        return answer_callback_query("custom_slippage", "Custom slippage coming soon!", True)
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['slippage'] = int(slippage)
    
    answer_callback_query("slippage_set", f"Slippage set to {slippage}%", True)
    return handle_settings(chat_id, message_id, user_id)

def handle_gas_setting(chat_id, message_id, user_id, data):
    """Handle gas setting"""
    gas_mode = data.replace("gas_", "").title()
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['gas_mode'] = gas_mode
    
    answer_callback_query("gas_set", f"Gas mode set to {gas_mode}", True)
    return handle_settings(chat_id, message_id, user_id)

def handle_language_setting(chat_id, message_id, user_id, data):
    """Handle language setting"""
    lang_code = data.replace("lang_", "").upper()
    lang_names = {"EN": "English", "ES": "Español", "FR": "Français", "DE": "Deutsch"}
    
    user_data_obj = get_user_data(user_id)
    user_data_obj['language'] = lang_code
    
    answer_callback_query("lang_set", f"Language set to {lang_names.get(lang_code, lang_code)}", True)
    return handle_settings(chat_id, message_id, user_id)

def handle_copy_referral(chat_id, user_id):
    """Handle copy referral"""
    user_data_obj = get_user_data(user_id)
    referral_link = f"https://t.me/{BOT_USERNAME}?start={user_data_obj['referral_code']}"
    
    return answer_callback_query("copy_referral", f"Referral link copied! Share: {referral_link}", True)

def main():
    """Main bot loop with better error handling"""
    print("🚀 Starting Telegram Bot with Enhanced Error Handling...")
    print(f"✅ Bot: @{BOT_USERNAME}")
    print("📱 Send /start to begin using the bot")
    print("🔄 Bot will retry connections automatically...")
    
    last_update_id = 0
    consecutive_errors = 0
    max_errors = 10
    
    while True:
        try:
            # Get updates
            updates = get_updates(offset=last_update_id + 1)
            
            if not updates or not updates.get('ok'):
                consecutive_errors += 1
                print(f"❌ Failed to get updates (attempt {consecutive_errors})")
                
                if consecutive_errors >= max_errors:
                    print("🔄 Too many errors, switching to mock mode...")
                    print("💡 Run 'python mock_bot.py' to test all features")
                    break
                
                time.sleep(5)
                continue
            
            # Reset error counter on success
            consecutive_errors = 0
            
            for update in updates.get('result', []):
                last_update_id = update['update_id']
                
                # Handle messages
                if 'message' in update:
                    message = update['message']
                    chat_id = message['chat']['id']
                    user_id = message['from']['id']
                    username = message['from'].get('username', 'User')
                    text = message.get('text', '')
                    
                    if text.startswith('/start'):
                        args = text.split()[1:] if len(text.split()) > 1 else None
                        handle_start_command(chat_id, user_id, username, args)
                    elif text.startswith('/search'):
                        args = text.split()[1:] if len(text.split()) > 1 else []
                        handle_search_command(chat_id, args)
                
                # Handle callback queries
                elif 'callback_query' in update:
                    callback_query = update['callback_query']
                    chat_id = callback_query['message']['chat']['id']
                    message_id = callback_query['message']['message_id']
                    user_id = callback_query['from']['id']
                    username = callback_query['from'].get('username', 'User')
                    callback_data = callback_query['data']
                    
                    # Answer callback query first
                    answer_callback_query(callback_query['id'])
                    
                    # Handle the callback
                    handle_callback_query(chat_id, message_id, callback_data, user_id, username)
            
            time.sleep(1)
            
        except KeyboardInterrupt:
            print("\n👋 Bot stopped by user")
            break
        except Exception as e:
            consecutive_errors += 1
            print(f"❌ Error in main loop: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()
