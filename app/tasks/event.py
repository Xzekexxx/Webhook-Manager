from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models.webhook import WebhookEndpoint
from app.errors.webhook import WebhookNotFound
from app.schemas.webhook import WebhookinBD
from app.tasks.webhook_tasks import send_webhook

async def dispatch_event(event: dict, db: AsyncSession):
    webhooks = await get_user_webhooks(event["user_id"], db)

    for webhook in webhooks:
        await send_webhook(event, webhook, db)


async def get_user_webhooks(user_id: int, db: AsyncSession):
    webhooks = (await db.execute(select(WebhookEndpoint).where(WebhookEndpoint.user_id == user_id))).scalars().all()

    if not webhooks:
        raise WebhookNotFound(detail="нет созданных вебхуков")

    return [WebhookinBD.model_validate(w).model_dump() for w in webhooks]