#!/usr/bin/env python3
"""
Test script to verify bot connection and functionality
"""

import requests
import time

def test_bot_connection():
    """Test if the bot is responding"""
    BOT_TOKEN = "7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E"
    BOT_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
    
    print("🔍 Testing bot connection...")
    
    # Test 1: Get bot info
    try:
        response = requests.get(f"{BOT_URL}/getMe", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                bot_info = data['result']
                print(f"✅ Bot Info: {bot_info.get('first_name')} (@{bot_info.get('username')})")
                print(f"✅ Bot ID: {bot_info.get('id')}")
                print(f"✅ Bot Link: https://t.me/{bot_info.get('username')}")
                return True
            else:
                print(f"❌ API Error: {data.get('description')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Connection Error: {e}")
        return False

def test_send_message():
    """Test sending a message to the bot"""
    BOT_TOKEN = "7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E"
    BOT_URL = f"https://api.telegram.org/bot{BOT_TOKEN}"
    
    print("\n📱 Testing message sending...")
    
    # You would need a real chat ID to test this
    # For now, just test the API endpoint
    try:
        # Test with a dummy chat ID (this will fail but we can see the error)
        response = requests.post(f"{BOT_URL}/sendMessage", data={
            'chat_id': 123456789,  # Dummy chat ID
            'text': 'Test message'
        }, timeout=10)
        
        if response.status_code == 200:
            print("✅ Message API is working")
            return True
        else:
            data = response.json()
            if data.get('error_code') == 400:  # Bad Request - expected with dummy chat ID
                print("✅ Message API is working (got expected error with dummy chat)")
                return True
            else:
                print(f"❌ Unexpected error: {data}")
                return False
    except Exception as e:
        print(f"❌ Message Error: {e}")
        return False

def main():
    """Main test function"""
    print("🤖 Telegram Bot Connection Test")
    print("=" * 40)
    
    # Test bot connection
    bot_ok = test_bot_connection()
    
    # Test message sending
    message_ok = test_send_message()
    
    print("\n📊 Test Results:")
    print(f"Bot Connection: {'✅ OK' if bot_ok else '❌ Failed'}")
    print(f"Message API: {'✅ OK' if message_ok else '❌ Failed'}")
    
    if bot_ok and message_ok:
        print("\n🎉 Bot is ready to use!")
        print("📱 Go to https://t.me/Polymarketsolanabot and send /start")
    else:
        print("\n🔧 Bot has connection issues")
        print("💡 Try running: python mock_bot.py for testing")

if __name__ == "__main__":
    main()
