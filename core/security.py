#import jwt
#from config import settings
from pwdlib import PasswordHash
#from datetime import datetime, timezone, timedelta
#from fastapi.security import OAuth2PasswordBearer


#ALGORITHM="HS256"
#ACCESS_TOKEN_EXPIRE_MINUTES= 30

password_hash= PasswordHash.recommended()

def hash_password(password:str):
    return password_hash.hash(password)

def verify_password(plain_password:str, hashed_password:str):
    return password_hash.verify(plain_password, hashed_password)

