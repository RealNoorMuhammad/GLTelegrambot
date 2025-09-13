import os
from dotenv import load_dotenv

load_dotenv()

# Bot configuration
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')

# Mock data for demonstration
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
    },
    {
        "id": "tesla_stock",
        "title": "Tesla Stock Above $300",
        "odds": 0.78,
        "price": "$0.78",
        "volume": "$1.2M",
        "liquidity": "$0.9M"
    },
    {
        "id": "ai_breakthrough",
        "title": "Major AI Breakthrough in 2024",
        "odds": 0.33,
        "price": "$0.33",
        "volume": "$3.7M",
        "liquidity": "$2.1M"
    }
]

# User data storage (in production, use a database)
user_data = {}

# Default settings
DEFAULT_SLIPPAGE = 10
DEFAULT_GAS_MODE = "Fast"
DEFAULT_LANGUAGE = "EN"
