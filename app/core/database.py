from fastapi import Request
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from app.core.config import settings
from sqlalchemy import text

# base for SQLAlchemy models
class Base(DeclarativeBase):
    pass

engine = create_async_engine(settings.DATABASE_URL, echo=True, future=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db(request: Request):
    async with AsyncSessionLocal() as session:
        tenant_schema = getattr(request.state, "tenant_schema", None)
        if tenant_schema:
            # Set search path on the active request session
            await session.execute(text(f'SET search_path TO "{tenant_schema}", public'))
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()