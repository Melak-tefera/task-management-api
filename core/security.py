from fastapi import Depends, HTTPException,status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from models.project_member import Projectmembers
from models.projects import Project
from core.roles import ProjectRole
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
    payload = {"sub": str(id),"exp": exp_date,"typ": "access"}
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




async def require_project_member(project_id:int, current_user:User=Depends(get_current_user), db:AsyncSession=Depends(get_db)):
    project= await db.get(Project,project_id)
    if project is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Project not found",)
    result= await db.execute(select(Projectmembers).where(Projectmembers.project_id==project_id, Projectmembers.user_id==current_user.id))
    membership= result.scalar_one_or_none()
    if membership is None:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,detail="You are not a member of this project",)
    return membership


async def require_project_role(allowed_role=list[ProjectRole]):
    async def role_checker(membership:Projectmembers=Depends(require_project_member)):
        if membership.role not in [role.value for role in allowed_role]:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="you are not allowed to do this",)
        return membership
    return role_checker

