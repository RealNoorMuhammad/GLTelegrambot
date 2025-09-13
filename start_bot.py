#!/usr/bin/env python3
"""
Bot startup script with multiple options and error handling
"""

import subprocess
import sys
import time
import requests

def test_internet_connection():
    """Test if we can reach the internet"""
    try:
        response = requests.get("https://httpbin.org/get", timeout=5)
        return response.status_code == 200
    except:
        return False

def test_telegram_api():
    """Test if we can reach Telegram API"""
    try:
        response = requests.get("https://api.telegram.org/bot7822967965:AAGMau39Np0kF0brpKz_qYIdgBBzXeZzQ5E/getMe", timeout=10)
        return response.status_code == 200
    except:
        return False

def run_bot(option):
    """Run the selected bot option"""
    if option == "1":
        print("🚀 Starting bot with python-telegram-bot library...")
        subprocess.run([sys.executable, "bot.py"])
    elif option == "2":
        print("🚀 Starting bot with direct API calls...")
        subprocess.run([sys.executable, "bot_api.py"])
    elif option == "3":
        print("🚀 Starting mock bot for testing...")
        subprocess.run([sys.executable, "mock_bot.py"])
    elif option == "4":
        print("🔍 Testing API integration...")
        subprocess.run([sys.executable, "api_integration.py"])

def main():
    """Main startup function"""
    print("🤖 Telegram Trading Bot Startup")
    print("=" * 40)
    
    # Test connections
    print("🔍 Testing connections...")
    internet_ok = test_internet_connection()
    telegram_ok = test_telegram_api()
    
    print(f"🌐 Internet: {'✅ OK' if internet_ok else '❌ Failed'}")
    print(f"📱 Telegram API: {'✅ OK' if telegram_ok else '❌ Failed'}")
    print()
    
    # Show options
    print("Choose how to run your bot:")
    print("1. Standard bot (python-telegram-bot library)")
    print("2. Direct API bot (custom implementation)")
    print("3. Mock bot (for testing without real bot)")
    print("4. Test API integration")
    print("5. Exit")
    print()
    
    while True:
        try:
            choice = input("Enter your choice (1-5): ").strip()
            
            if choice == "5":
                print("👋 Goodbye!")
                break
            elif choice in ["1", "2", "3", "4"]:
                run_bot(choice)
                break
            else:
                print("❌ Invalid choice. Please enter 1-5.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
