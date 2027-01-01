from fastapi import FastAPI
from auth import auth
from routers import projects_route

app= FastAPI(title="TASK_MANAGEMENT_API", version="1.0.0")

@app.get("/")
async def home():
    return  {"message": "Task Management API running"}

app.include_router(auth.router)
app.include_router(projects_route.router)
