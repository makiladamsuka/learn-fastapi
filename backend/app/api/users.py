from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.schemas.user import UserOut
from app.core.security import decode_token
from app.db.session import get_db
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


router = APIRouter(prefix='/users', tags=["users"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@router.get('/me', response_model=UserOut)
async def me(token: Annotated[str, Depends(oauth2_scheme)], db: Annotated[AsyncSession, Depends(get_db)]):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Couldnt validate credential",
        headers={"WWW-Authenticate": "Bearer"},
    )
    userid = decode_token(token=token, type="access")

    if userid is None:
        raise credentials_exception

    user = await db.get(User, userid)
    if user is None:
        raise credentials_exception
    return user