from telegram import InlineKeyboardButton, InlineKeyboardMarkup

def get_main_menu_keyboard():
    """Main menu keyboard with all sections"""
    keyboard = [
        [InlineKeyboardButton("📈 Markets", callback_data="markets")],
        [InlineKeyboardButton("👤 Profile", callback_data="profile")],
        [InlineKeyboardButton("🔗 Referrals", callback_data="referrals")],
        [InlineKeyboardButton("⚙️ Settings", callback_data="settings")],
        [InlineKeyboardButton("👥 Community", callback_data="community")],
        [InlineKeyboardButton("❓ Help", callback_data="help")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_back_keyboard():
    """Simple back button"""
    keyboard = [[InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]]
    return InlineKeyboardMarkup(keyboard)

def get_markets_keyboard():
    """Markets section keyboard"""
    keyboard = [
        [InlineKeyboardButton("🔍 Search Markets", callback_data="search_markets")],
        [InlineKeyboardButton("📊 Trending", callback_data="trending_markets")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_market_detail_keyboard(market_id):
    """Market detail page keyboard"""
    keyboard = [
        [InlineKeyboardButton("🟢 Buy", callback_data=f"buy_{market_id}")],
        [InlineKeyboardButton("🔴 Sell", callback_data=f"sell_{market_id}")],
        [InlineKeyboardButton("⬅️ Back", callback_data="markets")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_profile_keyboard():
    """Profile section keyboard"""
    keyboard = [
        [InlineKeyboardButton("💰 Withdraw (Coming Soon)", callback_data="withdraw_soon")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_referrals_keyboard():
    """Referrals section keyboard"""
    keyboard = [
        [InlineKeyboardButton("📋 Copy Referral Link", callback_data="copy_referral")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_settings_keyboard():
    """Settings section keyboard"""
    keyboard = [
        [InlineKeyboardButton("⚡ Slippage Settings", callback_data="slippage_settings")],
        [InlineKeyboardButton("⛽ Gas Mode", callback_data="gas_settings")],
        [InlineKeyboardButton("🌐 Language", callback_data="language_settings")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_slippage_keyboard(current_slippage=10):
    """Slippage settings keyboard"""
    keyboard = [
        [InlineKeyboardButton("5%", callback_data="slippage_5"),
         InlineKeyboardButton("10%", callback_data="slippage_10"),
         InlineKeyboardButton("15%", callback_data="slippage_15")],
        [InlineKeyboardButton("20%", callback_data="slippage_20"),
         InlineKeyboardButton("Custom", callback_data="slippage_custom")],
        [InlineKeyboardButton("⬅️ Back", callback_data="settings")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_gas_mode_keyboard(current_mode="Fast"):
    """Gas mode settings keyboard"""
    keyboard = [
        [InlineKeyboardButton("🐌 Slow", callback_data="gas_slow"),
         InlineKeyboardButton("⚡ Fast", callback_data="gas_fast")],
        [InlineKeyboardButton("🚀 Turbo", callback_data="gas_turbo"),
         InlineKeyboardButton("💥 Ultra", callback_data="gas_ultra")],
        [InlineKeyboardButton("⬅️ Back", callback_data="settings")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_language_keyboard():
    """Language settings keyboard"""
    keyboard = [
        [InlineKeyboardButton("🇺🇸 English", callback_data="lang_en"),
         InlineKeyboardButton("🇪🇸 Español", callback_data="lang_es")],
        [InlineKeyboardButton("🇫🇷 Français", callback_data="lang_fr"),
         InlineKeyboardButton("🇩🇪 Deutsch", callback_data="lang_de")],
        [InlineKeyboardButton("⬅️ Back", callback_data="settings")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_community_keyboard():
    """Community section keyboard"""
    keyboard = [
        [InlineKeyboardButton("📢 Join Telegram Channel", url="https://t.me/Polymarketsolanabot")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_help_keyboard():
    """Help section keyboard"""
    keyboard = [
        [InlineKeyboardButton("📚 View Docs", url="https://docs.yourproject.com")],
        [InlineKeyboardButton("⬅️ Back", callback_data="main_menu")]
    ]
    return InlineKeyboardMarkup(keyboard)

def get_order_confirmation_keyboard(market_id, action):
    """Order confirmation keyboard"""
    keyboard = [
        [InlineKeyboardButton("✅ Confirm Order", callback_data=f"confirm_{action}_{market_id}")],
        [InlineKeyboardButton("❌ Cancel", callback_data=f"market_detail_{market_id}")]
    ]
    return InlineKeyboardMarkup(keyboard)
