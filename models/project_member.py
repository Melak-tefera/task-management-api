from sqlalchemy import String, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from database import Base

class Projectmembers(Base):
    __tablename__ ="project_manager"
    __table_args__ =(UniqueConstraint("user_id","project_id", name="uq_project_member"),)
    
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id:Mapped[int]=mapped_column(ForeignKey("users.id"), index=True)
    project_id:Mapped[int]=mapped_column(ForeignKey("projects.id"), index=True)
    role:Mapped[str]=mapped_column(String(30), default="member")
    