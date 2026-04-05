from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Optional

class DeliveryAttempts(BaseModel):
    id: Optional[int] = None
    event_id: int
    webhook_id: int
    status: str
    response_code: int

    