from fastapi import FastAPI
from auth import auth

app= FastAPI(title="TASK_MANAGEMENT_API", version="1.0.0")

@app.get("/")
async def home():
    return  {"message": "Task Management API running"}

app.include_router(auth.router)
