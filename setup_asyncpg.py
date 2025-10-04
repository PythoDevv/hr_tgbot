#!/usr/bin/env python3.10
"""
Database setup script for HR Bot using asyncpg
"""

import asyncio
import sys
from database import db

async def setup_database():
    """Setup database and create tables"""
    try:
        print("🚀 Setting up HR Bot database...")
        
        # Create database connection
        await db.create()
        print("✅ Database connection established")
        
        # Create tables
        await db.create_tables()
        print("✅ All tables created successfully")
        
        print("\n🎉 Database setup completed successfully!")
        print("\nNext steps:")
        print("1. Update your .env file with correct database credentials")
        print("2. Add your bot token to .env file")
        print("3. Add admin IDs to .env file")
        print("4. Run: python3.10 main.py")
        
    except Exception as e:
        print(f"❌ Error setting up database: {e}")
        print("\nPlease make sure:")
        print("1. PostgreSQL is running")
        print("2. Database 'hr_bot_db' exists")
        print("3. User has proper permissions")
        print("4. Connection details in .env are correct")
        sys.exit(1)
    finally:
        await db.close()

async def test_connection():
    """Test database connection"""
    try:
        await db.create()
        print("✅ Database connection test successful")
        await db.close()
        return True
    except Exception as e:
        print(f"❌ Database connection test failed: {e}")
        return False

async def main():
    print("HR Bot Database Setup (asyncpg)")
    print("=" * 40)
    
    # Test connection first
    if not await test_connection():
        print("\n❌ Cannot connect to database. Please check your settings.")
        print("\nTo create database manually:")
        print("sudo -u postgres psql")
        print("CREATE DATABASE hr_bot_db;")
        print("CREATE USER hr_bot_user WITH PASSWORD 'your_password';")
        print("GRANT ALL PRIVILEGES ON DATABASE hr_bot_db TO hr_bot_user;")
        print("\\q")
        sys.exit(1)
    
    # Setup database
    await setup_database()

if __name__ == "__main__":
    asyncio.run(main())

