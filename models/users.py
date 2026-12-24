from sqlalchemy import Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from datetime import datetime

class User(Base):
    __tablename__="users"
    id: Mapped[int]=mapped_column(Integer,primary_key=True)
    fullname:Mapped[str]=mapped_column(String(200))
    email:Mapped[str]=mapped_column(String(255), unique=True, index=True)
    hashed_password:Mapped[str]=mapped_column(String(255))
    isactive:Mapped[bool]=mapped_column(Boolean, default=True)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True), server_default=func.now())
    