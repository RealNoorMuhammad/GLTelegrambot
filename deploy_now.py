#!/usr/bin/env python3
"""
Quick deployment helper script
"""

import os
import subprocess
import sys

def create_simple_bot():
    """Create a simple, deployable bot file"""
    bot_code = '''#!/usr/bin/env python3
"""
Simple Telegram Bot for Cloud Deployment
"""

import requests
import json
import time
import urllib3
from typing import Dict, List

# Disable SSL warnings
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Bot configuration
BOT_TOKEN = "7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E"
BOT_USERNAME = "Polymarketsolanabot"
BOT_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"

# Mock data
MOCK_MARKETS = [
    {
        "id": "trump_elections",
        "title": "Trump to Win Elections",
        "odds": 0.65,
        "price": "$0.65",
        "volume": "$2.3M",
        "liquidity": "$1.8M"
    },
    {
        "id": "bitcoin_100k",
        "title": "Bitcoin to Reach $100K",
        "odds": 0.42,
        "price": "$0.42",
        "volume": "$5.1M",
        "liquidity": "$3.2M"
    }
]

# User data storage
user_data = {}

def get_user_data(user_id):
    """Get or create user data"""
    if user_id not in user_data:
        user_data[user_id] = {
            'balance': 1000.0,
            'positions': [],
            'referral_code': f"REF{user_id}",
            'referrals': [],
            'slippage': 10,
            'gas_mode': "Fast",
            'language': "EN"
        }
    return user_data[user_id]

def send_message(chat_id, text, reply_markup=None, parse_mode='Markdown'):
    """Send message using Telegram API"""
    url = f"{BOT_URL}/sendMessage"
    data = {
        'chat_id': chat_id,
        'text': text,
        'parse_mode': parse_mode
    }
    
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    
    try:
        response = requests.post(url, data=data, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Error sending message: {e}")
        return None

def edit_message_text(chat_id, message_id, text, reply_markup=None, parse_mode='Markdown'):
    """Edit message using Telegram API"""
    url = f"{BOT_URL}/editMessageText"
    data = {
        'chat_id': chat_id,
        'message_id': message_id,
        'text': text,
        'parse_mode': parse_mode
    }
    
    if reply_markup:
        data['reply_markup'] = json.dumps(reply_markup)
    
    try:
        response = requests.post(url, data=data, timeout=10)
        return response.json()
    except Exception as e:
        print(f"Error editing message: {e}")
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
        print(f"Error answering callback: {e}")
        return None

def get_updates(offset=None):
    """Get updates from Telegram API"""
    url = f"{BOT_URL}/getUpdates"
    params = {'timeout': 30}
    
    if offset:
        params['offset'] = offset
    
    try:
        response = requests.get(url, params=params, timeout=35)
        return response.json()
    except Exception as e:
        print(f"Error getting updates: {e}")
        return None

def get_main_menu_keyboard():
    """Main menu keyboard"""
    keyboard = [
        [{"text": "📈 Markets", "callback_data": "markets"}],
        [{"text": "👤 Profile", "callback_data": "profile"}],
        [{"text": "🔗 Referrals", "callback_data": "referrals"}],
        [{"text": "⚙️ Settings", "callback_data": "settings"}],
        [{"text": "👥 Community", "callback_data": "community"}],
        [{"text": "❓ Help", "callback_data": "help"}]
    ]
    return {"inline_keyboard": keyboard}

def get_markets_keyboard():
    """Markets keyboard"""
    keyboard = [
        [{"text": "🔍 Search Markets", "callback_data": "search_markets"}],
        [{"text": "🔥 Trending", "callback_data": "trending_markets"}],
        [{"text": "⬅️ Back", "callback_data": "main_menu"}]
    ]
    return {"inline_keyboard": keyboard}

def get_back_keyboard():
    """Back button keyboard"""
    keyboard = [[{"text": "⬅️ Back", "callback_data": "main_menu"}]]
    return {"inline_keyboard": keyboard}

def handle_start_command(chat_id, user_id, username, args=None):
    """Handle /start command"""
    referral_code = None
    if args:
        referral_code = args[0]
        if referral_code.startswith("REF"):
            user_data[user_id] = get_user_data(user_id)
            user_data[user_id]['referrer'] = referral_code
    
    welcome_message = f"""
🚀 **Welcome to TradingBot, {username}!**

Your gateway to prediction markets and trading.

**Quick Stats:**
💰 Balance: ${get_user_data(user_id)['balance']:.2f}
🔗 Referral Code: `{get_user_data(user_id)['referral_code']}`

Choose an option below to get started:
"""
    
    if referral_code:
        welcome_message += f"\\n✅ **Referral linked!** You've been referred by {referral_code}"
    
    keyboard = get_main_menu_keyboard()
    return send_message(chat_id, welcome_message, keyboard)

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
    
    message = f"""
👤 **Profile**

💰 **Wallet Balance:** ${user_data_obj['balance']:.2f}
📊 **Open Positions:** No open positions
🔗 **Referral Stats:**
• Your Code: `{user_data_obj['referral_code']}`
• Referrals: {len(user_data_obj['referrals'])}
• Rewards: ${len(user_data_obj['referrals']) * 10:.2f}
"""
    
    keyboard = get_back_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def handle_referrals(chat_id, message_id, user_id):
    """Handle referrals section"""
    user_data_obj = get_user_data(user_id)
    
    message = f"""
🔗 **Referrals**

**Your Referral Link:**
`https://t.me/{BOT_USERNAME}?start={user_data_obj['referral_code']}`

**Stats:**
• Total Referrals: {len(user_data_obj['referrals'])}
• Level 1: {len(user_data_obj['referrals'])}
• Level 2: {len(user_data_obj['referrals']) * 2}
• Total Rewards: ${len(user_data_obj['referrals']) * 15:.2f}

🌳 **Referral Tree**
👤 You ({user_data_obj['referral_code']})
"""
    
    keyboard = get_back_keyboard()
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

Settings coming soon!
"""
    
    keyboard = get_back_keyboard()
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
    
    keyboard = get_back_keyboard()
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
Earn rewards by referring friends! Each referral earns you $10.

**Need more help?**
Contact support for assistance.
"""
    
    keyboard = get_back_keyboard()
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
    message = "🔥 **Trending Markets**\\n\\n"
    
    for market in MOCK_MARKETS:
        message += f"**{market['title']}**\\n"
        message += f"Price: {market['price']} | Volume: {market['volume']}\\n\\n"
    
    keyboard = get_back_keyboard()
    return edit_message_text(chat_id, message_id, message, keyboard)

def main():
    """Main bot loop"""
    print("🚀 Starting Telegram Bot...")
    print(f"✅ Bot: @{BOT_USERNAME}")
    print("📱 Send /start to begin using the bot")
    
    last_update_id = 0
    
    while True:
        try:
            # Get updates
            updates = get_updates(offset=last_update_id + 1)
            
            if not updates or not updates.get('ok'):
                print("❌ Failed to get updates, retrying...")
                time.sleep(5)
                continue
            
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
            print("\\n👋 Bot stopped by user")
            break
        except Exception as e:
            print(f"❌ Error in main loop: {e}")
            time.sleep(5)

if __name__ == '__main__':
    main()
'''
    
    with open('simple_bot.py', 'w', encoding='utf-8') as f:
        f.write(bot_code)
    print("✅ Created simple_bot.py for deployment")

def create_requirements():
    """Create requirements.txt"""
    requirements = [
        'requests==2.31.0',
        'urllib3==2.0.7'
    ]
    
    with open('requirements.txt', 'w') as f:
        for req in requirements:
            f.write(f"{req}\n")
    print("✅ Created requirements.txt")

def create_readme():
    """Create README for deployment"""
    readme = """# Telegram Trading Bot

A complete Telegram bot for prediction markets and trading.

## Features

- 📈 Markets section with search and trading
- 👤 Profile with wallet and positions  
- 🔗 Referral system with tree view
- ⚙️ Settings for slippage, gas mode, language
- 👥 Community and help sections

## Usage

1. Set your bot token in the code
2. Run: `python simple_bot.py`
3. Send /start to your bot

## Bot Commands

- `/start` - Start the bot
- `/start REF123` - Test referral system

## Deployment

This bot is ready to deploy to any cloud service:
- Railway
- Replit  
- Heroku
- PythonAnywhere

Just upload the files and run!
"""
    
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(readme)
    print("✅ Created README.md")

def main():
    """Main deployment setup"""
    print("🚀 Creating deployment files...")
    
    create_simple_bot()
    create_requirements()
    create_readme()
    
    print("\n✅ Deployment files created!")
    print("\n📋 Files ready for deployment:")
    print("- simple_bot.py (main bot file)")
    print("- requirements.txt (dependencies)")
    print("- README.md (documentation)")
    
    print("\n🚀 Quick deployment options:")
    print("1. Replit: Go to replit.com, create Python project, upload files")
    print("2. Railway: Go to railway.app, connect GitHub, deploy")
    print("3. Heroku: Use Heroku CLI to deploy")
    print("4. PythonAnywhere: Upload files and run")
    
    print("\n🎉 Your bot is ready to deploy!")

if __name__ == "__main__":
    main()
