from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2,max_length=150)
    description: str|None= Field(default=None, max_length=1000)
    
class ProjectResponse(BaseModel):
    id: int
    name: str
    description:str|None
    owner_id:int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)