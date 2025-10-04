import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, ADMIN_IDS
from database import db
from handlers import admin, user, excel

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def add_default_admin():
    """Add default admin to database"""
    try:
        default_admin_id = 935795577
        default_admin_name = "Default Admin"
        
        # Check if admin already exists
        existing_admin = await db.get_admin_by_telegram_id(default_admin_id)
        if not existing_admin:
            # Add default admin
            admin = await db.add_admin(default_admin_id, default_admin_name)
            if admin:
                logger.info(f"✅ Default admin added: {default_admin_name} (ID: {default_admin_id})")
            else:
                logger.warning(f"⚠️ Failed to add default admin: {default_admin_name}")
        else:
            logger.info(f"ℹ️ Default admin already exists: {existing_admin['name']} (ID: {default_admin_id})")
            
    except Exception as e:
        logger.error(f"❌ Error adding default admin: {e}")

async def main():
    # Create bot and dispatcher
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=MemoryStorage())
    
    # Include routers
    dp.include_router(user.router)
    dp.include_router(admin.router)
    dp.include_router(excel.router)
    
    # Create database connection and tables
    try:
        logger.info("Connecting to database...")
        await db.create()
        
        # Test database connection
        if not await db.health_check():
            raise Exception("Database health check failed")
        
        await db.create_tables()
        logger.info("Database connected and tables created successfully")
        
        # Add default admin
        await add_default_admin()
        
    except Exception as e:
        logger.error(f"Error connecting to database: {e}")
        logger.error("Please check your database configuration and ensure PostgreSQL is running")
        return
    
    # Start bot
    try:
        logger.info("Starting bot...")
        await dp.start_polling(bot)
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
    finally:
        logger.info("Shutting down...")
        await db.close()
        await bot.session.close()
        logger.info("Bot shutdown complete")

if __name__ == "__main__":
    asyncio.run(main())
