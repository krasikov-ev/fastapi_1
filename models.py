import datetime
import os

from sqlalchemy import DateTime, Integer, String, Text, Numeric, func
from sqlalchemy.ext.asyncio import AsyncAttrs, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, MappedColumn, mapped_column

POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "iswms")
POSTGRES_DB = os.getenv("POSTGRES_DB", "fastapi")
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5434")

POSTGRES_DSN = (
    f"postgresql+asyncpg://"
    f"{POSTGRES_USER}:{POSTGRES_PASSWORD}@"
    f"{POSTGRES_HOST}:{POSTGRES_PORT}/"
    f"{POSTGRES_DB}"
)

# POSTGRES_DSN = "sqlite+aiosqlite:///./advertisements.db"

engine = create_async_engine(POSTGRES_DSN)
Session = async_sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase, AsyncAttrs):

    @property
    def id_dict(self):
        return {"id": self.id}

class Advertisement(Base):
    __tablename__ = "advertisement"

    id: MappedColumn[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: MappedColumn[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    description: MappedColumn[str] = mapped_column(Text, nullable=False)
    price: MappedColumn[float] = mapped_column(Numeric(10, 2), nullable=False)
    created_at: MappedColumn[datetime.datetime] = mapped_column(
        DateTime, default=func.now()
    )
    owner: MappedColumn[str] = mapped_column(String(75), nullable=False)

    @property
    def dict(self):
        return {
            "id": self.id,
            'title': self.title,
            'description': self.description,
            'price' : self.price,
            'created_at': self.created_at.isoformat(),
            'owner': self.owner
        }

ORM_OBJ = Advertisement
ORM_CLS = type(Advertisement)

async def init_orm():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_orm():
    await engine.dispose()





    
