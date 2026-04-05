import jwt
import bcrypt
from typing import Annotated
from fastapi import Depends, HTTPException
from datetime import datetime, timezone, timedelta
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.models.webhook import WebhookEndpoint
from app.schemas.user import Users
from app.schemas.webhook import WebhookinBD
from app.core.config import get_settings
from app.db.models.user import User
from app.db.session import get_session

oauth2_scheme = OAuth2PasswordBearer(tokenUrl='login')

settings = get_settings()

def create_jwt_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCES_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

def get_user_from_token(token: Annotated[str, Depends(oauth2_scheme)]):
    payload = jwt.decode(token, settings.SECRET_KEY, algorithms=settings.ALGORITHM)
    expire = payload.get("exp")
    expire_time = datetime.fromtimestamp(int(expire), tz = timezone.utc)
    if not expire or expire_time < datetime.now(timezone.utc):
        raise HTTPException(detail="Токен истек")
    return payload.get("sub")

async def get_current_user(username: Annotated[str, Depends(get_user_from_token)], db: Annotated[AsyncSession, Depends(get_session)]):
    current_user = (await db.execute(select(User).where(username == User.username))).scalar_one_or_none()
    return Users.model_validate(current_user)

def hash_password(password: str):
    salt = bcrypt.gensalt()
    pwd_bytes = password.encode()
    return bcrypt.hashpw(pwd_bytes, salt)

def validate_password(password: str, hashed_password: str):
    return bcrypt.checkpw(password.encode(), hashed_password.encode('utf-8'))

async def get_user_webhooks(user_id: int, db: AsyncSession):
    webhooks = (await db.execute(select(WebhookEndpoint).where(WebhookEndpoint.user_id == user_id))).scalars().all()

    return [WebhookinBD.model_validate(w).model_dump() for w in webhooks]