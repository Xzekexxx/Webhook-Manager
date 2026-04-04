from sqlalchemy import ForeignKey, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base

class WebhookEndpoint(Base):
    __tablename__ = 'webhook'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] 
    url: Mapped[str]
    secret: Mapped[str]
    is_activate: Mapped[bool]
    
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    user = relationship("User", back_populates="webhook")
    deliveries = relationship("DeliveryAttempt", back_populates="webhook")


class Event(Base):
    __tablename__ = 'event'

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON())
    status: Mapped[str]

    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"))

    user = relationship("User", back_populates="event")
    deliveries = relationship("DeliveryAttempt", back_populates="event")


class DeliveryAttempt(Base):
    __tablename__ = "delivery"

    id: Mapped[int] = mapped_column(primary_key=True)

    event_id: Mapped[int] = mapped_column(ForeignKey("event.id"))
    webhook_id: Mapped[int] = mapped_column(ForeignKey("webhook.id"))

    status: Mapped[str] 
    response_code: Mapped[int] 

    event = relationship("Event", back_populates="delivery")
    webhook = relationship("WebhookEndpoint", back_populates="delivery")