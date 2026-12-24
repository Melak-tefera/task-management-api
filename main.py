from fastapi import FastAPI

app= FastAPI(title="TASK_MANAGEMENT_API", version="1.0.0")

@app.get("/")
async def home():
    return  {"message": "Task Management API running"}