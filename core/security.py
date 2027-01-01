from fastapi import Depends, HTTPException,status
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
import jwt
from config import settings
from pwdlib import PasswordHash
from datetime import datetime, timezone, timedelta
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import secrets
import hashlib


password_hash= PasswordHash.recommended()

def hash_password(password:str):
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str):
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(id:int):
    exp_date= datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(id),"exp": exp_date,"type": "access"}
    return jwt.encode(payload,settings.SECRET_KEY,algorithm=settings.ALGORITHM)

def create_refresh_token():
    return secrets.token_urlsafe(32)
def hash_refresh_token(token:str):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()

bearer_scheme= HTTPBearer(auto_error=False)
async def get_current_user(credential:HTTPAuthorizationCredentials|None= Depends(bearer_scheme),db:AsyncSession=Depends(get_db)):
    auth_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,detail="Invalid or expired authentication token",headers={"WWW-Authenticate": "Bearer"},)
    if credential is None:
        raise auth_error
    token= credential.credentials
    try:
        payload= jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM], options={"require":{"sub","exp","typ"}})
    except jwt.InvalidTokenError:
        raise auth_error
    subject= payload.get("sub")
    token_typ=payload.get("typ")
    
    if token_typ !="access":
        raise auth_error
    user_id=int(subject)
    user= await db.get(User, user_id)
    if user is None or not user.isactive:
        raise auth_error
    return user

        

