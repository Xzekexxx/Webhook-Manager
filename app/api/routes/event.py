from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from app.db.models.webhook import Event
from app.schemas.event import Events, EventsinDB
from app.schemas.user import Users
from app.core.security import get_current_user, hash_password, validate_password, create_jwt_token
from app.db.session import get_session
from app.services.event import dispatch_event

event = APIRouter()

@event.post('/events')
async def post_events(event_data: Events, db: Annotated[AsyncSession, Depends(get_session)], user: Annotated[Users, Depends(get_current_user)]):

    new_event = Event(
        user_id=user.id,
        type=event_data.type,
        payload=event_data.payload,
        status="pending"
    )

    db.add(new_event)
    await db.commit()
    await db.refresh(new_event)

    await dispatch_event(EventsinDB.model_validate(new_event).model_dump(), db)

    return {"message":"новый ивент создан"}