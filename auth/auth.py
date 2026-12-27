from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from schemas.userschema import UserCreate, UserResponse, UserLogin,TokenResponse
from core.security import hash_password,verify_password, create_access_token, get_current_user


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
    
@router.post("/login",response_model=TokenResponse)
async def login(data:UserLogin, db:AsyncSession=Depends(get_db)):
    email=str(data.email).lower()
    result= await db.execute(select(User).where(User.email==email))
    user= result.scalar_one_or_none()
    if user is None:
        raise HTTPException(status_code=401,detail="Invalid email or password")
    if not verify_password(data.hashed_password,user.hashed_password):
        raise HTTPException(status_code=401,detail="Invalid email or password")

    if not user.isactive:
        raise HTTPException(status_code=403,detail="Account is inactive")
    access_token=create_access_token(user.id)
    return TokenResponse(access_token=access_token,token_type="bearer")

@router.get("/me",response_model=UserResponse)
async def get_my_profile(current_user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    return current_user