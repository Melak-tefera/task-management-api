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
    email= str(data.email).lower()
    result = await db.execute(select(User).where(User.email== email))
    existing_email= result.scalar_one_or_none()
    if existing_email:
        raise HTTPException(status_code=409,detail="Email already registered")
    
    new_user= User(fullname=data.fullname, email=email,hashed_password=hash_password(data.hashed_password))
    db.add(new_user)
    try:
        await db.commit()
    except ImportError:
        await db.rollback()
        raise HTTPException( status_code=409,detail="Email already registered")
    await db.refresh(new_user)
    return new_user
    
    