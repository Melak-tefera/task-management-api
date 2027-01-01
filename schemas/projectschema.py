from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class ProjectCreate(BaseModel):
    ame: str = Field(min_length=2,max_length=50)
    description: str= Field(min_length=5, max_length=300)
    
class ProjectResponse(BaseModel):
    id: int
    name: str
    description:str
    owner_is:int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)