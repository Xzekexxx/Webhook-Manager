from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, BackgroundTasks

from app.db.models.webhook import Event
from app.errors.event import InvalidCredentials
from app.schemas.event import Events, EventsinDB
from app.schemas.user import Users
from app.core.security import get_current_user
from app.db.session import get_session
from app.tasks.event import dispatch_event


event = APIRouter()

@event.post('/events')
async def post_events(event_data: Events, background_tasks: BackgroundTasks,db: Annotated[AsyncSession, Depends(get_session)], user: Annotated[Users, Depends(get_current_user)]):

    try:
        new_event = Event(
            user_id=user.id,
            type=event_data.type,
            payload=event_data.payload,
            status="pending"
        )

        db.add(new_event)
        await db.commit()
        await db.refresh(new_event)
    except:
        raise InvalidCredentials(detail="неверно введенные данные")


    background_tasks.add_task(dispatch_event, EventsinDB.model_validate(new_event).model_dump(), db)


    return {"message":"новый ивент создан"}