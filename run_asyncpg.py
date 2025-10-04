#!/usr/bin/env python3.10
"""
Simple run script for HR Bot using asyncpg
"""

import os
import sys
import subprocess
import asyncio

def check_requirements():
    """Check if all requirements are installed"""
    try:
        import aiogram
        import asyncpg
        import openpyxl
        import phonenumbers
        import pydantic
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
        print("ADMIN_IDS=123456789,987654321")
        print("DB_HOST=localhost")
        print("DB_PORT=5432")
        print("DB_NAME=hr_bot_db")
        print("DB_USER=hr_bot_user")
        print("DB_PASSWORD=your_password")
        return False
    
    # Check if required variables are set
    from dotenv import load_dotenv
    load_dotenv()
    
    required_vars = ['BOT_TOKEN', 'ADMIN_IDS', 'DB_HOST', 'DB_NAME', 'DB_USER', 'DB_PASSWORD']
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

async def test_database():
    """Test database connection with health check"""
    try:
        from database import db
        await db.create()
        
        # Test health check
        if await db.health_check():
            print("✅ Database connection and health check successful")
            await db.close()
            return True
        else:
            print("❌ Database health check failed")
            await db.close()
            return False
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        print("Please check your database configuration and ensure PostgreSQL is running")
        print("You can run: python3.10 setup_asyncpg.py")
        return False

async def main():
    print("🚀 Starting HR Bot (asyncpg version)...")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        sys.exit(1)
    
    # Test database connection
    if not await test_database():
        sys.exit(1)
    
    # Run the bot
    try:
        print("🤖 Starting bot...")
        import main
        await main.main()
    except KeyboardInterrupt:
        print("\n👋 Bot stopped by user")
    except Exception as e:
        print(f"❌ Error running bot: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
