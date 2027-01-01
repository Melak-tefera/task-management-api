from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from models.projects import Project
from models.project_member import Projectmembers
from schemas.projectschema import ProjectCreate,ProjectResponse
from core.security import get_current_user
from core.roles import ProjectRole




router= APIRouter(prefix="/projects", tags=["PROJECTS"])
@router.post("/", response_model=ProjectResponse)
async def create_project(data:ProjectCreate, current_user:User=Depends(get_current_user), db:AsyncSession=Depends(get_db)):
    project=Project(name=data.name, description=data.description,  owner_id=current_user.id)
    db.add(project)
    try:
        await db.flush()
        membership= Projectmembers(user_id= current_user.id, project_id=project.id, role=ProjectRole.OWNER.value)
        db.add(membership)
        await db.commit()
    except Exception:
        await db.rollback()
        raise
    await db.refresh(project)
    return project