from sqlalchemy import Text, String, ForeignKey, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from database import Base
from datetime import datetime

class Task(Base):
    __tablename__ ="tasks"
    id:Mapped[int]=mapped_column(primary_key=True)
    title:Mapped[str]=mapped_column(String(255), index=True)
    description:Mapped[str|None]=mapped_column(Text, nullable=True)
    status:Mapped[str]=mapped_column(String(50),default="pending")
    priority:Mapped[str]=mapped_column(String(50),default="medium")
    project_id:Mapped[int]=mapped_column(ForeignKey("projects.id"), index=True)
    assigned_to:Mapped[int]=mapped_column(ForeignKey("users.id"), nullable=True,index=True)
    created_at:Mapped[datetime]=mapped_column(DateTime(timezone=True), server_default=func.now())
    due_date:Mapped[datetime]=mapped_column(DateTime(timezone=True)) 