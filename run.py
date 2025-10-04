#!/usr/bin/env python3
"""
Simple run script for HR Bot
"""

import os
import sys
import subprocess

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import aiogram
        import asyncpg
        import openpyxl
        import phonenumbers
        print("✅ All requirements are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing requirement: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    if not os.path.exists('.env'):
        print("❌ .env file not found!")
        print("Please create .env file with the following variables:")
        print("BOT_TOKEN=your_bot_token_here")
        print("DATABASE_URL=postgresql://username:password@localhost:5432/hr_bot_db")
        print("ADMIN_IDS=123456789,987654321")
        return False
    
    # Check if required variables are set
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['BOT_TOKEN', 'DATABASE_URL', 'ADMIN_IDS']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please update your .env file")
        return False
    
    print("✅ Environment variables are set")
    return True

def main():
    print("🚀 Starting HR Bot...")
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        sys.exit(1)
    
    # Run the bot
    try:
        print("🤖 Starting bot...")
        import main
        import asyncio
        asyncio.run(main.main())
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error running bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

