from typing import Union, Optional
import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
import logging
import asyncio
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

class Database:
    def __init__(self):
        self.pool: Union[Pool, None] = None
        self._connection_retries = 3
        self._retry_delay = 1

    async def create(self):
        """Create database connection pool with retry logic"""
        for attempt in range(self._connection_retries):
            try:
                self.pool = await asyncpg.create_pool(
                    user=DB_USER,
                    password=DB_PASSWORD,
                    host=DB_HOST,
                    port=DB_PORT,
                    database=DB_NAME,
                    min_size=1,
                    max_size=10,
                    command_timeout=60,
                    server_settings={
                        'jit': 'off',
                        'application_name': 'hr_bot'
                    }
                )
                logger.info("Database connection pool created successfully")
                return
            except Exception as e:
                logger.warning(f"Database connection attempt {attempt + 1} failed: {e}")
                if attempt < self._connection_retries - 1:
                    await asyncio.sleep(self._retry_delay * (attempt + 1))
                else:
                    logger.error("Failed to create database connection pool after all retries")
                    raise

    async def health_check(self) -> bool:
        """Check if database connection is healthy"""
        try:
            if not self.pool:
                return False
            async with self.pool.acquire() as connection:
                await connection.fetchval("SELECT 1")
            return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    async def reconnect(self):
        """Reconnect to database"""
        logger.info("Attempting to reconnect to database...")
        if self.pool:
            await self.pool.close()
        await self.create()

    @asynccontextmanager
    async def get_connection(self):
        """Get database connection with automatic retry"""
        if not self.pool:
            raise Exception("Database pool not initialized")
        
        connection = None
        try:
            connection = await self.pool.acquire()
            yield connection
        except Exception as e:
            logger.error(f"Database operation failed: {e}")
            # Try to reconnect if connection is lost
            if "connection" in str(e).lower() or "closed" in str(e).lower():
                await self.reconnect()
                connection = await self.pool.acquire()
                yield connection
            else:
                raise
        finally:
            if connection:
                await self.pool.release(connection)

    async def execute(self, command, *args,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False
                      ):
        """Execute database command with proper error handling and retry logic"""
        try:
            async with self.get_connection() as connection:
                connection: Connection
                async with connection.transaction():
                    if fetch:
                        result = await connection.fetch(command, *args)
                    elif fetchval:
                        result = await connection.fetchval(command, *args)
                    elif fetchrow:
                        result = await connection.fetchrow(command, *args)
                    elif execute:
                        result = await connection.execute(command, *args)
                    else:
                        raise ValueError("No operation specified (fetch, fetchval, fetchrow, or execute)")
                return result
        except Exception as e:
            logger.error(f"Database execute failed: {e}")
            logger.error(f"Command: {command}")
            logger.error(f"Args: {args}")
            raise

    async def execute_with_retry(self, command, *args, max_retries=3, **kwargs):
        """Execute database command with retry logic"""
        for attempt in range(max_retries):
            try:
                return await self.execute(command, *args, **kwargs)
            except Exception as e:
                if attempt < max_retries - 1:
                    logger.warning(f"Database operation failed, retrying... (attempt {attempt + 1}/{max_retries})")
                    await asyncio.sleep(self._retry_delay * (attempt + 1))
                    # Try to reconnect
                    await self.reconnect()
                else:
                    logger.error(f"Database operation failed after {max_retries} attempts: {e}")
                    raise

    # Users table
    async def create_table_users(self):
        sql = """
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            username VARCHAR(255) NULL,
            first_name VARCHAR(255) NULL,
            last_name VARCHAR(255) NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_users_telegram_id ON users(telegram_id);
        """
        await self.execute(sql, execute=True)

    # Admins table
    async def create_table_admins(self):
        sql = """
        CREATE TABLE IF NOT EXISTS admins (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            name VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_admins_telegram_id ON admins(telegram_id);
        """
        await self.execute(sql, execute=True)

    # Groups table
    async def create_table_groups(self):
        sql = """
        CREATE TABLE IF NOT EXISTS groups (
            id SERIAL PRIMARY KEY,
            telegram_id BIGINT NOT NULL UNIQUE,
            name VARCHAR(255) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_groups_telegram_id ON groups(telegram_id);
        """
        await self.execute(sql, execute=True)

    # Positions table
    async def create_table_positions(self):
        sql = """
        CREATE TABLE IF NOT EXISTS positions (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            is_active BOOLEAN DEFAULT TRUE,
            created_at TIMESTAMP DEFAULT NOW()
        );
        """
        await self.execute(sql, execute=True)

    # Applications table
    async def create_table_applications(self):
        sql = """
        CREATE TABLE IF NOT EXISTS applications (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            telegram_id BIGINT NOT NULL,
            full_name VARCHAR(255) NOT NULL,
            birth_date VARCHAR(50) NOT NULL,
            profession VARCHAR(255),
            address TEXT NOT NULL,
            phone_number VARCHAR(20) NOT NULL,
            has_car BOOLEAN DEFAULT FALSE,
            previous_work TEXT NULL,
            education VARCHAR(255),
            has_conviction BOOLEAN,
            is_married BOOLEAN,
            expected_salary VARCHAR(100) NOT NULL,
            image_path VARCHAR(500) NULL,
            desired_position TEXT,
            experience TEXT,
            planned_duration TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_applications_user_id ON applications(user_id);
        CREATE INDEX IF NOT EXISTS idx_applications_telegram_id ON applications(telegram_id);
        CREATE INDEX IF NOT EXISTS idx_applications_created_at ON applications(created_at);
        """
        await self.execute(sql, execute=True)

    async def migrate_applications_table(self):
        """Idempotent migration: drop NOT NULL on legacy columns, add new columns."""
        migrations = [
            "ALTER TABLE applications ALTER COLUMN profession DROP NOT NULL",
            "ALTER TABLE applications ALTER COLUMN education DROP NOT NULL",
            "ALTER TABLE applications ALTER COLUMN has_conviction DROP NOT NULL",
            "ALTER TABLE applications ALTER COLUMN is_married DROP NOT NULL",
            "ALTER TABLE applications ALTER COLUMN image_path DROP NOT NULL",
        ]
        new_columns = [
            ("desired_position", "TEXT"),
            ("experience", "TEXT"),
            ("planned_duration", "TEXT"),
        ]
        async with self.get_connection() as conn:
            # Drop NOT NULL constraints — ignore if column doesn't have the constraint
            for sql in migrations:
                try:
                    await conn.execute(sql)
                except Exception:
                    pass
            # Add new columns if not exist
            for col_name, col_type in new_columns:
                try:
                    await conn.execute(
                        f"ALTER TABLE applications ADD COLUMN IF NOT EXISTS {col_name} {col_type}"
                    )
                except Exception:
                    pass

    # User methods
    async def add_user(self, telegram_id, username=None, first_name=None, last_name=None):
        sql = """
        INSERT INTO users (telegram_id, username, first_name, last_name) 
        VALUES($1, $2, $3, $4) 
        ON CONFLICT (telegram_id) DO NOTHING
        RETURNING *
        """
        return await self.execute(sql, telegram_id, username, first_name, last_name, fetchrow=True)

    async def get_user_by_telegram_id(self, telegram_id):
        sql = "SELECT * FROM users WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetchrow=True)

    async def get_all_users(self):
        sql = "SELECT * FROM users ORDER BY created_at DESC"
        return await self.execute(sql, fetch=True)

    # Admin methods
    async def add_admin(self, telegram_id, name):
        sql = """
        INSERT INTO admins (telegram_id, name) 
        VALUES($1, $2) 
        ON CONFLICT (telegram_id) DO UPDATE SET name=$2
        RETURNING *
        """
        return await self.execute(sql, telegram_id, name, fetchrow=True)

    async def get_admin_by_telegram_id(self, telegram_id):
        sql = "SELECT * FROM admins WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetchrow=True)

    async def get_all_admins(self):
        sql = "SELECT * FROM admins ORDER BY created_at DESC"
        return await self.execute(sql, fetch=True)

    async def delete_admin(self, telegram_id):
        sql = "DELETE FROM admins WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, execute=True)

    # Group methods
    async def add_group(self, telegram_id, name):
        sql = """
        INSERT INTO groups (telegram_id, name) 
        VALUES($1, $2) 
        ON CONFLICT (telegram_id) DO UPDATE SET name=$2
        RETURNING *
        """
        return await self.execute(sql, telegram_id, name, fetchrow=True)

    async def get_group_by_telegram_id(self, telegram_id):
        sql = "SELECT * FROM groups WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, fetchrow=True)

    async def get_all_groups(self):
        sql = "SELECT * FROM groups ORDER BY created_at DESC"
        return await self.execute(sql, fetch=True)

    async def delete_group(self, telegram_id):
        sql = "DELETE FROM groups WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, execute=True)

    # Position methods
    async def add_position(self, name: str):
        sql = """
        INSERT INTO positions (name) VALUES ($1) RETURNING *
        """
        return await self.execute(sql, name, fetchrow=True)

    async def get_positions(self, active_only: bool = True):
        if active_only:
            sql = "SELECT * FROM positions WHERE is_active = TRUE ORDER BY created_at DESC"
        else:
            sql = "SELECT * FROM positions ORDER BY created_at DESC"
        return await self.execute(sql, fetch=True)

    async def get_position_by_id(self, position_id: int):
        sql = "SELECT * FROM positions WHERE id = $1"
        return await self.execute(sql, position_id, fetchrow=True)

    async def delete_position(self, position_id: int):
        sql = "DELETE FROM positions WHERE id = $1"
        return await self.execute(sql, position_id, execute=True)

    # Application methods
    async def add_application(self, user_id, telegram_id, full_name, birth_date,
                              address, phone_number, has_car, expected_salary,
                              desired_position=None, experience=None, planned_duration=None):
        sql = """
        INSERT INTO applications (user_id, telegram_id, full_name, birth_date,
                                  address, phone_number, has_car, expected_salary,
                                  desired_position, experience, planned_duration)
        VALUES($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
        RETURNING *
        """
        return await self.execute(sql, user_id, telegram_id, full_name, birth_date,
                                  address, phone_number, has_car, expected_salary,
                                  desired_position, experience, planned_duration, fetchrow=True)

    async def get_application_by_id(self, application_id):
        sql = "SELECT * FROM applications WHERE id=$1"
        return await self.execute(sql, application_id, fetchrow=True)

    async def get_all_applications(self):
        sql = "SELECT * FROM applications ORDER BY created_at DESC"
        return await self.execute(sql, fetch=True)

    async def get_applications_count(self):
        sql = "SELECT COUNT(*) FROM applications"
        return await self.execute(sql, fetchval=True)

    async def get_users_count(self):
        sql = "SELECT COUNT(*) FROM users"
        return await self.execute(sql, fetchval=True)

    # Additional User Management Methods
    async def update_user(self, telegram_id, username=None, first_name=None, last_name=None):
        sql = """
        UPDATE users 
        SET username=COALESCE($2, username), 
            first_name=COALESCE($3, first_name), 
            last_name=COALESCE($4, last_name)
        WHERE telegram_id=$1
        RETURNING *
        """
        return await self.execute(sql, telegram_id, username, first_name, last_name, fetchrow=True)

    async def delete_user(self, telegram_id):
        sql = "DELETE FROM users WHERE telegram_id=$1"
        return await self.execute(sql, telegram_id, execute=True)

    async def search_users(self, search_term):
        sql = """
        SELECT * FROM users 
        WHERE first_name ILIKE $1 OR last_name ILIKE $1 OR username ILIKE $1
        ORDER BY created_at DESC
        """
        search_pattern = f"%{search_term}%"
        return await self.execute(sql, search_pattern, fetch=True)

    # Additional Application Management Methods
    async def get_applications_by_user(self, telegram_id):
        sql = "SELECT * FROM applications WHERE telegram_id=$1 ORDER BY created_at DESC"
        return await self.execute(sql, telegram_id, fetch=True)

    async def get_applications_by_date_range(self, start_date, end_date):
        sql = """
        SELECT * FROM applications 
        WHERE created_at BETWEEN $1 AND $2 
        ORDER BY created_at DESC
        """
        return await self.execute(sql, start_date, end_date, fetch=True)

    async def search_applications(self, search_term):
        sql = """
        SELECT * FROM applications
        WHERE full_name ILIKE $1 OR phone_number ILIKE $1 OR desired_position ILIKE $1
        ORDER BY created_at DESC
        """
        search_pattern = f"%{search_term}%"
        return await self.execute(sql, search_pattern, fetch=True)

    async def get_applications_by_profession(self, profession):
        sql = "SELECT * FROM applications WHERE desired_position ILIKE $1 ORDER BY created_at DESC"
        search_pattern = f"%{profession}%"
        return await self.execute(sql, search_pattern, fetch=True)

    async def get_recent_applications(self, limit=10):
        sql = "SELECT * FROM applications ORDER BY created_at DESC LIMIT $1"
        return await self.execute(sql, limit, fetch=True)

    async def get_application_stats(self):
        sql = """
        SELECT
            COUNT(*) as total_applications,
            COUNT(CASE WHEN has_car = true THEN 1 END) as with_car
        FROM applications
        """
        return await self.execute(sql, fetchrow=True)

    async def get_applications_by_month(self, year, month):
        sql = """
        SELECT * FROM applications 
        WHERE EXTRACT(YEAR FROM created_at) = $1 AND EXTRACT(MONTH FROM created_at) = $2
        ORDER BY created_at DESC
        """
        return await self.execute(sql, year, month, fetch=True)

    async def delete_application(self, application_id):
        sql = "DELETE FROM applications WHERE id=$1"
        return await self.execute(sql, application_id, execute=True)

    # Statistics Methods
    async def get_daily_stats(self):
        sql = """
        SELECT 
            DATE(created_at) as date,
            COUNT(*) as applications_count
        FROM applications 
        WHERE created_at >= CURRENT_DATE - INTERVAL '30 days'
        GROUP BY DATE(created_at)
        ORDER BY date DESC
        """
        return await self.execute(sql, fetch=True)

    async def get_profession_stats(self):
        sql = """
        SELECT
            desired_position,
            COUNT(*) as count
        FROM applications
        GROUP BY desired_position
        ORDER BY count DESC
        """
        return await self.execute(sql, fetch=True)

    # Initialize all tables
    async def create_tables(self):
        await self.create_table_users()
        await self.create_table_admins()
        await self.create_table_groups()
        await self.create_table_applications()
        await self.create_table_positions()
        await self.migrate_applications_table()
        print("✅ All tables created successfully")

    async def get_admin_by_telegram_id(self, telegram_id: int):
        """Get admin by telegram ID"""
        try:
            async with self.get_connection() as conn:
                query = "SELECT * FROM admins WHERE telegram_id = $1"
                result = await conn.fetchrow(query, telegram_id)
                return dict(result) if result else None
        except Exception as e:
            print(f"Error getting admin by telegram_id: {e}")
            return None

    async def get_group_by_telegram_id(self, telegram_id: int):
        """Get group by telegram ID"""
        try:
            async with self.get_connection() as conn:
                query = "SELECT * FROM groups WHERE telegram_id = $1"
                result = await conn.fetchrow(query, telegram_id)
                return dict(result) if result else None
        except Exception as e:
            print(f"Error getting group by telegram_id: {e}")
            return None

    async def delete_admin(self, telegram_id: int):
        """Delete admin by telegram ID"""
        try:
            async with self.get_connection() as conn:
                query = "DELETE FROM admins WHERE telegram_id = $1"
                result = await conn.execute(query, telegram_id)
                return result == "DELETE 1"
        except Exception as e:
            print(f"Error deleting admin: {e}")
            return False

    async def delete_group(self, telegram_id: int):
        """Delete group by telegram ID"""
        try:
            async with self.get_connection() as conn:
                query = "DELETE FROM groups WHERE telegram_id = $1"
                result = await conn.execute(query, telegram_id)
                return result == "DELETE 1"
        except Exception as e:
            print(f"Error deleting group: {e}")
            return False

    async def close(self):
        if self.pool:
            await self.pool.close()


# Global database instance
db = Database()