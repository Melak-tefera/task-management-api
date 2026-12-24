from sqlalchemy import Integer, String, Text, DateTime, ForeignKey,func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from datetime import datetime

class Project(Base):
    __tablename__="projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(150))
    description:Mapped[str|None]=mapped_column(Text,nullable=True)
    owner_id: Mapped[int] = mapped_column(ForeignKey("users.id"),index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),server_default=func.now())