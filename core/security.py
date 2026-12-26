import jwt
from config import settings
from pwdlib import PasswordHash
from datetime import datetime, timezone, timedelta
from fastapi.security import OAuth2PasswordBearer


password_hash= PasswordHash.recommended()

def hash_password(password:str):
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str):
    return password_hash.verify(plain_password, hashed_password)

def create_access_token(id:int):
    exp_date= datetime.now(timezone.utc)+timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(id),"exp": exp_date,"type": "access"}

    return jwt.encode(payload,settings.SECRET_KEY,algorithm=settings.ALGORITHM)
    

