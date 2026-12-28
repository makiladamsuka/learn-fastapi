import jwt
from pwdlib import PasswordHash
from datetime import timedelta, timezone, datetime
from app.core.config import settings
password_hasher = PasswordHash.recommended()
ALGORITHM = 'HS256'

def hash_password(password: str) -> str:
    return password_hasher.hash(password)


def verify_password(password: str, hashed_stored_password: str) -> bool:
    return password_hasher.verify(password, hashed_stored_password)


def create_token(subject: str, type: str, life_time: timedelta) -> str:
    expire = datetime.now(timezone.utc) + life_time

    payload = {"sub": subject, "type": type, "exp": expire}

    return jwt.encode(payload=payload, key=settings.SECRET_KEY, algorithm=ALGORITHM)

def create_access_token(subject: str) -> str:
    return create_token(subject, "access", timedelta(minutes=settings.access_token_expiry))

def create_refresh_token(subject: str) -> str:
    return create_token(subject, "refresh", timedelta(days=settings.refresh_token_expiry))


def decode_token(token: str, type: str) -> str | None:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[ALGORITHM])

    except jwt.InvalidTokenError:
        return None

    if payload.get("type") != type:
        return None

    return payload.get("sub")
    