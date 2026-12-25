from sqlalchemy.ext.asyncio import (create_async_engine,AsyncSession, async_sessionmaker)
from sqlalchemy.orm import DeclarativeBase
from config import settings

engine=create_async_engine(settings.DATABASE_URL,echo=True)#echo=true means echo=True makes the SQLAlchemy engine log every SQL statement it sends to the database, along with the parameters. This is useful for debugging because you can see the SQL your code generates.
Sessionlocal= async_sessionmaker(bind=engine, class_=AsyncSession,expire_on_commit=False)
class Base(DeclarativeBase):
    pass
async def get_db():
    async with Sessionlocal() as db:
        yield db
        