from sqlalchemy.ext.asyncio import AsyncSession
import httpx
import hmac
import hashlib
import json
from app.db.models.webhook import DeliveryAttempt



async def send_webhook(event: dict, webhook: dict, db: AsyncSession):
    try:
        signature = generate_signature(webhook["secret"], event["payload"])

        async with httpx.AsyncClient() as client:
            response = await client.post(
                webhook["url"],
                json=event["payload"],
                headers={
                    "X-Signature": signature
                },
                timeout=5.0
            )

        status = "success" if response.status_code < 300 else "failed"

        await save_delivery(
            event_id=event["id"],
            webhook_id=webhook["id"],
            status=status,
            response_code=response.status_code,
            db=db
        )

    except Exception:

        await save_delivery(
            event_id=event["id"],
            webhook_id=webhook["id"],
            status="failed",
            response_code=0,
            db=db
        )

def generate_signature(secret: str, payload: dict) -> str:
    return hmac.new(secret.encode(), json.dumps(payload).encode(), hashlib.sha256).hexdigest()

async def save_delivery(event_id, webhook_id, status, response_code,  db: AsyncSession):
    delivery = DeliveryAttempt(
        event_id=event_id,
        webhook_id=webhook_id,
        status=status,
        response_code=response_code
    )

    db.add(delivery)
    await db.commit()