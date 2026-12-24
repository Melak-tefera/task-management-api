from sqlalchemy import Text, String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from datetime import datetime

class Comment(Base):
    __tablename__ ="comments"
    id:Mapped[int]=mapped_column(primary_key=True)
    content:Mapped[str]=mapped_column(Text)
    task_id:Mapped[int]=mapped_column(ForeignKey("tasks.id"), index=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"),index=True)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True), server_default=func.now())
    