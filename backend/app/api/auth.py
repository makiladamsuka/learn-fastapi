from typing import Annotated

from fastapi import Depends, APIRouter, status, HTTPException
from fastapi.concurrency import run_in_threadpool
from fastapi.security.oauth2 import OAuth2PasswordRequestForm
from sqlalchemy import select

from app.schemas.user import UserIn, UserOut
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.models.user import User
from app.schemas.token import Token


router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/signup", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def signup(userin: UserIn, db: Annotated[AsyncSession, Depends(get_db)]):
    email = userin.email.lower()
    #look for exsiting email
    result = await db.execute(select(User).where(User.email == email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="email already stored")


    hashed = await run_in_threadpool(hash_password, userin.passward)
    user = User(email= email, hashed_password=hashed, full_name= userin.fullname)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/login", response_model=Token)
async def login(db: Annotated[AsyncSession, Depends(get_db)],
                form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    email = form_data.username.lower()
    result = await db.execute(select(User).where(User.email == email))
    user = result.scalar_one_or_none()
    login_error = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect Email or Passward")

    if user is None:
        raise login_error
    if not await run_in_threadpool(verify_password, form_data.password, user.hashed_password):
        raise login_error

    return Token(
        access_token= create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id))
    )