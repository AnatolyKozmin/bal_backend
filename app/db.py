from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from typing import AsyncGenerator
from .config import DATABASE_URL

# Support converting a sync postgresql URL to an asyncpg URL when a default is used.
if DATABASE_URL.startswith('postgresql+psycopg2'):
    ASYNC_DATABASE_URL = DATABASE_URL.replace('psycopg2', 'asyncpg', 1)
elif DATABASE_URL.startswith('postgresql://'):
    ASYNC_DATABASE_URL = DATABASE_URL.replace('postgresql://', 'postgresql+asyncpg://', 1)
else:
    ASYNC_DATABASE_URL = DATABASE_URL

engine = create_async_engine(ASYNC_DATABASE_URL, future=True)
async_session = async_sessionmaker(bind=engine, expire_on_commit=False, class_=AsyncSession)
Base = declarative_base()

async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency - yields an async SQLAlchemy session."""
    async with async_session() as session:
        yield session
