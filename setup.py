#!/usr/bin/env python3
"""
Setup script for Telegram Trading Bot
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Requirements installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error installing requirements: {e}")
        return False

def create_env_file():
    """Create .env file if it doesn't exist"""
    if not os.path.exists('.env'):
        print("Creating .env file...")
        with open('.env', 'w') as f:
            f.write("TELEGRAM_BOT_TOKEN=your_bot_token_here\n")
        print("✅ .env file created! Please add your bot token.")
        return True
    else:
        print("✅ .env file already exists!")
        return True

def main():
    """Main setup function"""
    print("🚀 Setting up Telegram Trading Bot...")
    
    # Install requirements
    if not install_requirements():
        return False
    
    # Create .env file
    if not create_env_file():
        return False
    
    print("\n🎉 Setup complete!")
    print("\nNext steps:")
    print("1. Get a bot token from @BotFather on Telegram")
    print("2. Add your token to the .env file")
    print("3. Run: python bot.py")
    
    return True

if __name__ == "__main__":
    main()
