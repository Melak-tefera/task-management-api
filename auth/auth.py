from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from schemas.userschema import UserCreate, UserResponse
from core.security import hash_password

router= APIRouter(prefix="/auth", tags=["AUTHENTICATION"])
@router.post("/register", response_model=UserResponse)
async def register(data:UserCreate, db:AsyncSession=Depends(get_db)):
    
    
    