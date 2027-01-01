from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from models.users import User
from models.projects import Project
from models.project_member import Projectmembers
from schemas.projectschema import ProjectCreate,ProjectResponse
from core.security import get_current_user, require_project_member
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

@router.get("/", response_model= list[ProjectResponse])
async def get_all_my_projects(db:AsyncSession=Depends(get_db), current_user:User=Depends(get_current_user)):
    statement= (select(Project).join(Projectmembers, Project.id==Projectmembers.project_id).where(Projectmembers.user_id==current_user.id).order_by(Project.created_at.desc()))
    result= await db.execute(statement)
    projects= result.scalars().all()
    return projects

@router.get("/{project_id}", response_model=ProjectResponse)
async def get_project_by_project_id(project_id:int, db:AsyncSession=Depends(get_db), membership=Depends(require_project_member)):
    project= await db.get(Project, project_id)
    return project
    