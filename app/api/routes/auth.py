from fastapi import APIRouter, Depends, HTTPException
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.security import OAuth2PasswordRequestForm

from app.db.models.user import User
from app.schemas.user import Users, CreateUser
from app.core.security import get_current_user, hash_password, validate_password, create_jwt_token
from app.db.session import get_session


auth = APIRouter()

@auth.post("/reg")
async def reg(user_data: CreateUser, db: Annotated[AsyncSession, Depends(get_session)]):
    current_user = (await db.execute(select(User).where(user_data.username==User.username))).scalar_one_or_none()
    if current_user:
        raise HTTPException(detail="такой пользователь уже существует")

    hashed_password = hash_password(user_data.password)

    new_user = User(
        username=user_data.username,
        email=user_data.email,
        password=hashed_password.decode('utf-8')
    )

    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)

    return {"message": "пользователь успешно создан"}

@auth.post("/login")
async def login(user_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: Annotated[AsyncSession, Depends(get_session)]):
    get_user = (await db.execute(select(User).where(User.username == user_data.username))).scalar_one_or_none()

    if not get_user:
        raise HTTPException(detail="такого пользователя не существует")
    check_password = validate_password(user_data.password, get_user.password)

    if check_password:
        token = create_jwt_token({'sub': user_data.username})
        return {"access_token": token, "token_type": "bearer"}
    else:
        raise HTTPException(detail="Invalid credentials")

@auth.get("/about_user")
async def about_current_user(current_user: Annotated[Users, Depends(get_current_user)]):
    return {"username": current_user.username,
            "email": current_user.email}