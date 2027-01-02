from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI

from app.core.config import settings
from app.database.connection import (
    connect_to_database,
    close_database_connection,
)
from app.api.v1.router import router as api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # MongoDB connection
    mongodb_client, database = await connect_to_database()

    app.state.mongodb_client = mongodb_client
    app.state.database = database

    # Shared HTTPX client

    http_client = httpx.AsyncClient(
        timeout=settings.HTTP_TIMEOUT,
    )

    app.state.http_client = http_client

    print("Auth Service started successfully!")

    try:
        yield

    finally:
        await app.state.http_client.aclose()
        await close_database_connection()

        print("Auth Service stopped successfully!")


app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
    debug=settings.DEBUG,
    lifespan=lifespan
)

app.include_router(
    api_router,
    prefix="/api/v1",
)

@app.get("/")
async def home():
    return {
        "service": "ShopSphere Auth Service",
        "status": "running",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
    }