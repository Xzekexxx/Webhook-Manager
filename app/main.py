from fastapi import FastAPI

from app.api.routes.auth import auth



app = FastAPI()

app.include_router(auth)

@app.get("/")
async def home():
    return "hello"