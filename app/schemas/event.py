from pydantic import BaseModel, EmailStr, ConfigDict

class Events(BaseModel):
    type: str
    payload: dict

class EventsinDB(BaseModel):
    id: int
    user_id: int
    type: str
    payload: dict

    model_config = ConfigDict(from_attributes=True)

    