from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from datetime import datetime, timezone, timedelta
from config import settings
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from models.refreshtokens import RefreshToken
from schemas.userschema import UserCreate, UserResponse, UserLogin,TokenResponse, RefreshTokenRequest,LogoutResponse
from core.security import hash_password,verify_password, create_access_token, get_current_user, create_refresh_token, hash_refresh_token




async def create_token_pair(id:int, db:AsyncSession)->TokenResponse:
    access_token=create_access_token(id)
    raw_refresh_token= create_refresh_token()
    refresh_token_hash= hash_refresh_token(raw_refresh_token)
    exp_at= datetime.now(timezone.utc)+timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    refresh_record= RefreshToken(user_id=id, token_hash=refresh_token_hash, expires_at=exp_at, revoked=False,)
    db.add(refresh_record)

    return TokenResponse(access_token=access_token, refresh_token=raw_refresh_token, token_type="bearer")
    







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
    
    token_pair= await create_token_pair(user.id, db)
    await db.commit()
    return token_pair





@router.post("/refresh", response_model=TokenResponse)
async def refresh(data:RefreshTokenRequest, db:AsyncSession=Depends(get_db)):
    incoming_token=hash_refresh_token(data.refresh_token)
    current_time= datetime.now(timezone.utc)
    result= await db.execute(update(RefreshToken).where(RefreshToken.token_hash==incoming_token,RefreshToken.revoked.is_(False),RefreshToken.expires_at>current_time).values(revoked=True).returning(RefreshToken.user_id))
    user_id=result.scalar_one_or_none()
    if user_id is None:
         raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid or expired refresh token",)
    user= await db.get(User, user_id)
    if user is None or not user.isactive:
        await db.commit()
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid or expired refresh token",)
    token_pair= await create_token_pair(user.id, db)
    await db.commit()
    return  token_pair







@router.post("/logout", response_model=LogoutResponse )
async def logout(data:RefreshTokenRequest, db:AsyncSession=Depends(get_db)):
    incoming_token= hash_refresh_token(data.refresh_token)
    result= await db.execute(update(RefreshToken).where(RefreshToken.token_hash==incoming_token,RefreshToken.revoked.is_(False)).values(revoked=True))
    await db.commit()
    return LogoutResponse(message="logout sucussfully")
    
    
    




@router.get("/me",response_model=UserResponse)
async def get_my_profile(current_user:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    return current_user