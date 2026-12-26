from typing import Annotated

from fastapi import Depends, APIRouter, status, HTTPException
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select

from app.schemas.user import UserIn, UserOut
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import hash_password, verify_password
from app.models.user import User


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(userin: UserIn, db: Annotated[AsyncSession, Depends(get_db)]):
    email = userin.lower()
    #look for exsiting email
    result = db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already stored")


    hashed = await run_in_threadpool(hash_password, userin.passward)
    user = User(email= email, hashed_password=hashed, full_name= userin.fullname)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user