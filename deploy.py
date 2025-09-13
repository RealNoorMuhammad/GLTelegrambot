#!/usr/bin/env python3
"""
Deployment script for cloud services
"""

import os
import subprocess
import sys

def create_procfile():
    """Create Procfile for Heroku"""
    with open('Procfile', 'w') as f:
        f.write('web: python bot_fixed.py\n')
    print("✅ Created Procfile for Heroku")

def create_requirements():
    """Create requirements.txt"""
    requirements = [
        'requests==2.31.0',
        'python-telegram-bot==20.7',
        'python-dotenv==1.0.0',
        'flask==2.3.3',
        'urllib3==2.0.7'
    ]
    
    with open('requirements.txt', 'w') as f:
        for req in requirements:
            f.write(f"{req}\n")
    print("✅ Updated requirements.txt")

def create_runtime():
    """Create runtime.txt for Python version"""
    with open('runtime.txt', 'w') as f:
        f.write('python-3.11.0\n')
    print("✅ Created runtime.txt")

def create_gitignore():
    """Create .gitignore"""
    gitignore_content = """
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Environment
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Bot specific
user_data.json
bot_data.json
"""
    
    with open('.gitignore', 'w') as f:
        f.write(gitignore_content)
    print("✅ Created .gitignore")

def create_readme():
    """Create README for deployment"""
    readme_content = """# Telegram Trading Bot

A complete Telegram bot for prediction markets and trading.

## Features

- 📈 Markets section with search and trading
- 👤 Profile with wallet and positions
- 🔗 Referral system with tree view
- ⚙️ Settings for slippage, gas mode, language
- 👥 Community and help sections
- 🤖 Mock trading system with confirmations

## Deployment

### Heroku
1. Install Heroku CLI
2. `heroku create your-bot-name`
3. `git push heroku main`

### Railway
1. Connect GitHub repo
2. Deploy automatically

### Replit
1. Upload files
2. Run `python bot_fixed.py`

## Environment Variables

Set `BOT_TOKEN` in your environment or .env file.

## Usage

Send `/start` to your bot to begin!
"""
    
    with open('README.md', 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print("✅ Created README.md")

def main():
    """Main deployment setup"""
    print("🚀 Setting up deployment files...")
    
    create_procfile()
    create_requirements()
    create_runtime()
    create_gitignore()
    create_readme()
    
    print("\n✅ Deployment files created!")
    print("\n📋 Next steps:")
    print("1. Initialize git: git init")
    print("2. Add files: git add .")
    print("3. Commit: git commit -m 'Initial commit'")
    print("4. Deploy to Heroku: heroku create your-bot-name")
    print("5. Push: git push heroku main")
    print("\n🎉 Your bot will be live on the cloud!")

if __name__ == "__main__":
    main()
