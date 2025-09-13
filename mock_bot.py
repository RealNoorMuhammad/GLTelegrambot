#!/usr/bin/env python3
"""
Mock Telegram Bot - Test the UI without a real bot token
This simulates all the bot interactions for testing purposes
"""

import json
import time
from config import MOCK_MARKETS, user_data, DEFAULT_SLIPPAGE, DEFAULT_GAS_MODE, DEFAULT_LANGUAGE
from keyboards import *

class MockUser:
    def __init__(self, user_id, username="TestUser"):
        self.id = user_id
        self.username = username

class MockMessage:
    def __init__(self, text, user_id=12345, username="TestUser"):
        self.text = text
        self.from_user = MockUser(user_id, username)
        self.effective_user = self.from_user

class MockQuery:
    def __init__(self, data, user_id=12345, username="TestUser"):
        self.data = data
        self.from_user = MockUser(user_id, username)
        self.message = MockMessage("")

    async def answer(self, text="", show_alert=False):
        print(f"🔔 Alert: {text}")

    async def edit_message_text(self, text, reply_markup=None, parse_mode=None):
        print(f"\n📱 Bot Response:")
        print("=" * 50)
        print(text)
        if reply_markup:
            print("\n🔘 Available Buttons:")
            for row in reply_markup.inline_keyboard:
                for button in row:
                    print(f"  • {button.text} (callback: {button.callback_data})")
        print("=" * 50)

class MockBot:
    def __init__(self):
        self.running = True
        self.user_id = 12345
        self.username = "TestUser"
        self.current_context = None

    def get_user_data(self, user_id):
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

    async def start_command(self, message_text="", referral_code=None):
        """Handle /start command with referral detection"""
        user_id = self.user_id
        username = self.username
        
        # Check for referral parameter
        if referral_code:
            user_data[user_id] = self.get_user_data(user_id)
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
💰 Balance: ${self.get_user_data(user_id)['balance']:.2f}
🔗 Referral Code: `{self.get_user_data(user_id)['referral_code']}`

Choose an option below to get started:
"""
        
        if referral_code:
            welcome_message += f"\n✅ **Referral linked!** You've been referred by {referral_code}"
        
        await self.show_message(welcome_message, get_main_menu_keyboard())

    async def search_command(self, search_term):
        """Handle /search command"""
        if not search_term:
            await self.show_message("Please provide a search term. Example: /search trump")
            return
        
        search_term = search_term.lower()
        matching_markets = [market for market in MOCK_MARKETS 
                           if search_term in market['title'].lower()]
        
        if not matching_markets:
            await self.show_message(f"No markets found for '{search_term}'")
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
        
        await self.show_message(message, InlineKeyboardMarkup(keyboard))

    async def handle_button_click(self, callback_data):
        """Handle button callbacks"""
        data = callback_data
        user_id = self.user_id
        
        if data == "main_menu":
            await self.show_main_menu()
        elif data == "markets":
            await self.show_markets()
        elif data == "profile":
            await self.show_profile(user_id)
        elif data == "referrals":
            await self.show_referrals(user_id)
        elif data == "settings":
            await self.show_settings(user_id)
        elif data == "community":
            await self.show_community()
        elif data == "help":
            await self.show_help()
        elif data == "search_markets":
            await self.show_message(
                "🔍 **Search Markets**\n\nUse /search <keyword> to find markets.\n\nExample: /search trump",
                get_back_keyboard()
            )
        elif data == "trending_markets":
            await self.show_trending_markets()
        elif data.startswith("market_detail_"):
            market_id = data.replace("market_detail_", "")
            await self.show_market_detail(market_id)
        elif data.startswith("buy_") or data.startswith("sell_"):
            action, market_id = data.split("_", 1)
            await self.show_order_flow(market_id, action)
        elif data.startswith("confirm_"):
            parts = data.split("_", 2)
            action, market_id = parts[1], parts[2]
            await self.confirm_order(market_id, action)
        elif data.startswith("slippage_"):
            await self.handle_slippage_setting(data)
        elif data.startswith("gas_"):
            await self.handle_gas_setting(data)
        elif data.startswith("lang_"):
            await self.handle_language_setting(data)
        elif data == "copy_referral":
            await self.copy_referral_link(user_id)
        elif data == "withdraw_soon":
            print("🔔 Alert: 💸 Withdrawal feature coming soon!")

    async def show_message(self, text, reply_markup=None):
        """Show a message with optional keyboard"""
        print(f"\n📱 Bot Response:")
        print("=" * 50)
        print(text)
        if reply_markup:
            print("\n🔘 Available Buttons:")
            for row in reply_markup.inline_keyboard:
                for button in row:
                    print(f"  • {button.text} (callback: {button.callback_data})")
        print("=" * 50)

    async def show_main_menu(self):
        """Show main menu"""
        user_id = self.user_id
        user_data_obj = self.get_user_data(user_id)
        
        message = f"""
🏠 **Main Menu**

💰 Balance: ${user_data_obj['balance']:.2f}
🔗 Referral Code: `{user_data_obj['referral_code']}`

Choose an option below:
"""
        
        await self.show_message(message, get_main_menu_keyboard())

    async def show_markets(self):
        """Show markets section"""
        message = """
📈 **Markets**

Explore prediction markets and trading opportunities.

Choose an option:
"""
        
        await self.show_message(message, get_markets_keyboard())

    async def show_trending_markets(self):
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
        
        await self.show_message(message, InlineKeyboardMarkup(keyboard))

    async def show_market_detail(self, market_id):
        """Show market detail page"""
        market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
        if not market:
            print("🔔 Alert: Market not found")
            return
        
        message = f"""
📊 **{market['title']}**

💰 **Current Price:** {market['price']}
📈 **Volume:** {market['volume']}
💧 **Liquidity:** {market['liquidity']}

Choose an action:
"""
        
        await self.show_message(message, get_market_detail_keyboard(market_id))

    async def show_order_flow(self, market_id, action):
        """Show order flow (Buy/Sell)"""
        market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
        if not market:
            print("🔔 Alert: Market not found")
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
        
        await self.show_message(message, get_order_confirmation_keyboard(market_id, action))

    async def confirm_order(self, market_id, action):
        """Confirm and execute order"""
        market = next((m for m in MOCK_MARKETS if m['id'] == market_id), None)
        if not market:
            print("🔔 Alert: Market not found")
            return
        
        action_text = "Buy" if action == "buy" else "Sell"
        
        # Mock order execution
        user_id = self.user_id
        user_data_obj = self.get_user_data(user_id)
        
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
        
        await self.show_message(success_message, get_back_keyboard())

    async def show_profile(self, user_id):
        """Show profile section"""
        user_data_obj = self.get_user_data(user_id)
        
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
        
        await self.show_message(message, get_profile_keyboard())

    async def show_referrals(self, user_id):
        """Show referrals section"""
        user_data_obj = self.get_user_data(user_id)
        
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
`https://t.me/your_bot?start={user_data_obj['referral_code']}`

**Stats:**
• Total Referrals: {len(user_data_obj['referrals'])}
• Level 1: {len(user_data_obj['referrals'])}
• Level 2: {len(user_data_obj['referrals']) * 2}
• Total Rewards: ${len(user_data_obj['referrals']) * 15:.2f}

{tree_text}
"""
        
        await self.show_message(message, get_referrals_keyboard())

    async def copy_referral_link(self, user_id):
        """Copy referral link to clipboard"""
        user_data_obj = self.get_user_data(user_id)
        referral_link = f"https://t.me/your_bot?start={user_data_obj['referral_code']}"
        
        print(f"🔔 Alert: Referral link copied! Share: {referral_link}")

    async def show_settings(self, user_id):
        """Show settings section"""
        user_data_obj = self.get_user_data(user_id)
        
        message = f"""
⚙️ **Settings**

**Current Configuration:**
• Slippage: {user_data_obj['slippage']}%
• Gas Mode: {user_data_obj['gas_mode']}
• Language: {user_data_obj['language']}

Choose a setting to modify:
"""
        
        await self.show_message(message, get_settings_keyboard())

    async def handle_slippage_setting(self, data):
        """Handle slippage setting changes"""
        slippage = data.replace("slippage_", "")
        
        if slippage == "custom":
            print("🔔 Alert: Custom slippage coming soon!")
            return
        
        user_data_obj = self.get_user_data(self.user_id)
        user_data_obj['slippage'] = int(slippage)
        
        print(f"🔔 Alert: Slippage set to {slippage}%")
        await self.show_settings(self.user_id)

    async def handle_gas_setting(self, data):
        """Handle gas mode setting changes"""
        gas_mode = data.replace("gas_", "").title()
        
        user_data_obj = self.get_user_data(self.user_id)
        user_data_obj['gas_mode'] = gas_mode
        
        print(f"🔔 Alert: Gas mode set to {gas_mode}")
        await self.show_settings(self.user_id)

    async def handle_language_setting(self, data):
        """Handle language setting changes"""
        lang_code = data.replace("lang_", "").upper()
        lang_names = {"EN": "English", "ES": "Español", "FR": "Français", "DE": "Deutsch"}
        
        user_data_obj = self.get_user_data(self.user_id)
        user_data_obj['language'] = lang_code
        
        print(f"🔔 Alert: Language set to {lang_names.get(lang_code, lang_code)}")
        await self.show_settings(self.user_id)

    async def show_community(self):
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
        
        await self.show_message(message, get_community_keyboard())

    async def show_help(self):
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
        
        await self.show_message(message, get_help_keyboard())

    def run_interactive_demo(self):
        """Run an interactive demo of the bot"""
        print("🚀 Welcome to the Mock Telegram Bot Demo!")
        print("This simulates all the bot functionality without needing a real token.")
        print("\nAvailable commands:")
        print("  /start [referral_code] - Start the bot")
        print("  /search <keyword> - Search markets")
        print("  /menu - Show main menu")
        print("  /quit - Exit demo")
        print("\nYou can also click buttons by typing their callback data (e.g., 'markets', 'profile')")
        
        while True:
            try:
                user_input = input("\n💬 Enter command or button: ").strip()
                
                if user_input.lower() in ['/quit', '/exit', 'quit', 'exit']:
                    print("👋 Goodbye!")
                    break
                elif user_input.startswith('/start'):
                    parts = user_input.split()
                    referral = parts[1] if len(parts) > 1 else None
                    import asyncio
                    asyncio.run(self.start_command(referral_code=referral))
                elif user_input.startswith('/search'):
                    parts = user_input.split(' ', 1)
                    search_term = parts[1] if len(parts) > 1 else ""
                    import asyncio
                    asyncio.run(self.search_command(search_term))
                elif user_input == '/menu':
                    import asyncio
                    asyncio.run(self.show_main_menu())
                elif user_input in ['markets', 'profile', 'referrals', 'settings', 'community', 'help']:
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input.startswith('market_detail_'):
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input.startswith('buy_') or user_input.startswith('sell_'):
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input.startswith('confirm_'):
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input.startswith('slippage_') or user_input.startswith('gas_') or user_input.startswith('lang_'):
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input == 'copy_referral':
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                elif user_input == 'withdraw_soon':
                    import asyncio
                    asyncio.run(self.handle_button_click(user_input))
                else:
                    print("❓ Unknown command. Try /start, /search, /menu, or a button name.")
                    
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                print(f"❌ Error: {e}")

if __name__ == "__main__":
    bot = MockBot()
    bot.run_interactive_demo()
