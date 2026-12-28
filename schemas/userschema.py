from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class UserCreate(BaseModel):
    fullname: str = Field(min_length=2,max_length=150)
    email: EmailStr
    hashed_password: str = Field(min_length=8,max_length=128)
    
class UserResponse(BaseModel):
    id: int
    fullname: str
    email: EmailStr
    isactive: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
    
class UserLogin(BaseModel):
    email: EmailStr
    hashed_password: str = Field(min_length=8,max_length=128)

class TokenResponse(BaseModel):
    access_token: str
    refresh_token:str
    token_type: str = "bearer"

class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(
        min_length=1,
        max_length=256,
    )

class LogoutResponse(BaseModel):
    message: str