from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from sqlmodel import SQLModel
from config import get_settings
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse

settings = get_settings()

# Convert DATABASE_URL to use asyncpg driver and handle SSL parameters
database_url = settings.DATABASE_URL
if database_url.startswith("postgresql://"):
    database_url = database_url.replace("postgresql://", "postgresql+asyncpg://", 1)

# Parse URL and remove asyncpg-incompatible parameters
parsed = urlparse(database_url)
query_params = parse_qs(parsed.query)

# Remove sslmode and channel_binding (asyncpg doesn't support these)
query_params.pop('sslmode', None)
query_params.pop('channel_binding', None)

# Reconstruct URL without incompatible parameters
new_query = urlencode(query_params, doseq=True)
database_url = urlunparse((
    parsed.scheme,
    parsed.netloc,
    parsed.path,
    parsed.params,
    new_query,
    parsed.fragment
))

# Create async engine with Neon PostgreSQL configuration
engine = create_async_engine(
    database_url,
    echo=False,  # Set to True for SQL query logging
    pool_size=5,
    max_overflow=10,
    pool_pre_ping=True,  # Verify connections before using
    connect_args={"ssl": "require"}  # SSL configuration for asyncpg
)

# Create async session factory
async_session_maker = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db():
    """
    Dependency that provides an async database session.

    Yields:
        AsyncSession: Database session

    Usage:
        @app.get("/endpoint")
        async def endpoint(db: AsyncSession = Depends(get_db)):
            # Use db session here
    """
    async with async_session_maker() as session:
        try:
            yield session
        finally:
            await session.close()


async def create_db_and_tables():
    """
    Create all database tables.

    Note: This should only be used in development.
    For production, use Alembic migrations.
    """
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
