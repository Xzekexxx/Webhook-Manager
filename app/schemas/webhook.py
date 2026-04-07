from pydantic import BaseModel, ConfigDict

class Webhook(BaseModel):
    url: str
    is_activate: bool


class WebhookinBD(BaseModel):
    id: int
    user_id: int
    url: str
    secret: str
    is_activate: bool

    model_config = ConfigDict(from_attributes=True)

class WebhooksOUT(BaseModel):
    id: int
    user_id: int
    url: str
    secret: str
    is_activate: bool

    model_config = ConfigDict(from_attributes=True)

