from fastapi import FastAPI, Depends
from app.core.config import settings
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from sqlalchemy import text
from app.api import auth, users

app = FastAPI(title=settings.app_name, version="1.0.0")
app.include_router(auth.router)
app.include_router(users.router)
async def get_time():
    from datetime import datetime
    return datetime.utcnow()


@app.get("/")
async def home():
    return {"message": "Welcome to the FastAPI application!"}



@app.get("/greeting")
async def greeting(time: Annotated[str, Depends(get_time)]):
    return {"message": "Hello, World!", "time": time}


@app.get("/health")
async def health(db: Annotated[AsyncSession, Depends(get_db)]):
    await db.execute(text("SELECT 1"))  # Simple query to check database connectivity
    return {"status": "healthy", "database": "ok"}