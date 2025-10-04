#!/usr/bin/env python3
"""
Script to add default admin to the database
"""

import asyncio
from database import db

async def add_default_admin():
    """Add default admin to database"""
    try:
        # Create database connection
        await db.create()
        
        default_admin_id = 935795577
        default_admin_name = "Default Admin"
        
        # Check if admin already exists
        existing_admin = await db.get_admin_by_telegram_id(default_admin_id)
        if not existing_admin:
            # Add default admin
            admin = await db.add_admin(default_admin_id, default_admin_name)
            if admin:
                print(f"✅ Default admin added successfully!")
                print(f"   ID: {admin['telegram_id']}")
                print(f"   Name: {admin['name']}")
                print(f"   Created: {admin['created_at']}")
            else:
                print(f"❌ Failed to add default admin")
        else:
            print(f"ℹ️ Default admin already exists:")
            print(f"   ID: {existing_admin['telegram_id']}")
            print(f"   Name: {existing_admin['name']}")
            print(f"   Created: {existing_admin['created_at']}")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        await db.close()

if __name__ == "__main__":
    asyncio.run(add_default_admin())
