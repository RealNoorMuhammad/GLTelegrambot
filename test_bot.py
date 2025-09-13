#!/usr/bin/env python3
"""
Simple test to verify bot token and connectivity
"""

import requests
import time

def test_bot_connection():
    """Test if the bot token works"""
    token = "7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E"
    
    print("🔍 Testing bot connection...")
    
    try:
        # Test with a simple request
        url = f"https://api.telegram.org/bot{token}/getMe"
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('ok'):
                bot_info = data['result']
                print("✅ Bot connection successful!")
                print(f"🤖 Bot Name: {bot_info.get('first_name')}")
                print(f"📱 Username: @{bot_info.get('username')}")
                print(f"🆔 Bot ID: {bot_info.get('id')}")
                print(f"🔗 Bot Link: https://t.me/{bot_info.get('username')}")
                return True
            else:
                print(f"❌ API Error: {data.get('description')}")
                return False
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print("⏰ Connection timeout - this might be a network issue")
        return False
    except requests.exceptions.ConnectionError:
        print("🌐 Connection error - check your internet connection")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    test_bot_connection()
