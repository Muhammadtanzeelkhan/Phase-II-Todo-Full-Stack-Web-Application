"""
Database initialization script.

Run this script to create all database tables.
Usage: python init_db.py
"""
import asyncio
from database import create_db_and_tables


async def main():
    """Initialize database tables."""
    print("Creating database tables...")
    await create_db_and_tables()
    print("[OK] Database tables created successfully!")


if __name__ == "__main__":
    asyncio.run(main())
