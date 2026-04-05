from fastapi import FastAPI

from app.api.routes.event import event
from app.api.routes.webhook import webhook
from app.api.routes.auth import auth



app = FastAPI()

app.include_router(auth)
app.include_router(webhook)
app.include_router(event)

@app.get("/")
async def home():
    return "hello"