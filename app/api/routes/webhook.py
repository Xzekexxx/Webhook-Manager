import secrets
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from fastapi.security import OAuth2PasswordRequestForm
from fastapi import APIRouter, Depends, HTTPException
from starlette import status

from app.db.models.user import User
from app.db.models.webhook import WebhookEndpoint
from app.schemas.user import Users, CreateUser
from app.core.security import get_current_user, hash_password, validate_password, create_jwt_token
from app.db.session import get_session
from app.schemas.webhook import Webhook, WebhookinBD, WebhooksOUT

webhook = APIRouter()

@webhook.post("/webhooks")
async def create_webhook(webhook_data: Webhook, user: Annotated[Users, Depends(get_current_user)], db: Annotated[AsyncSession, Depends(get_session)]):
    new_secret = secrets.token_hex(32)

    new_webhook = WebhookEndpoint(
        user_id = user.id,
        url = webhook_data.url,
        secret = new_secret,
        is_activate = webhook_data.is_activate
        )

    db.add(new_webhook)
    await db.commit()
    await db.refresh(new_webhook)

    return {"message": "new webhook created"}

@webhook.get("/webhooks")
async def get_webhook(db: Annotated[AsyncSession, Depends(get_session)], user: Annotated[Users, Depends(get_current_user)]):
    cur_webhooks = (await db.execute(select(WebhookEndpoint).where(WebhookEndpoint.user_id==user.id))).scalars().all()
    
    if cur_webhooks:
        return {"webhooks": [WebhooksOUT.model_validate(i).model_dump() for i in cur_webhooks]}
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="нет созданных вебхуков")
    
@webhook.put("/webhooks/{id}")
async def put_webhook(id: int, webhook_data: Webhook, db: Annotated[AsyncSession, Depends(get_session)], user: Annotated[Users, Depends(get_current_user)]):
    user_webhooks = (await db.execute(select(WebhookEndpoint).where(WebhookEndpoint.user_id==user.id))).scalars().all()

    current_webhook = next((wh for wh in user_webhooks if wh.id == id), None)
    
    if not current_webhook:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Webhook not found")

 

    current_webhook.url = webhook_data.url
    current_webhook.is_activate = webhook_data.is_activate
        
    
    await db.commit()
    await db.refresh(current_webhook)

    return {"message": "вубхук был изменён"}

@webhook.delete("/del_webhooks/{id}")
async def del_webhook(id: int, db: Annotated[AsyncSession, Depends(get_session)], user: Annotated[Users, Depends(get_current_user)]):
    user_webhooks = (await db.execute(select(WebhookEndpoint).where(WebhookEndpoint.user_id==user.id))).scalars().all()

    current_webhook = next((wh for wh in user_webhooks if wh.id == id), None)
    
    if not current_webhook:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Webhook not found")
    
    await db.delete(current_webhook)
    await db.commit()

    return {"message": "вубхук был удалён"}