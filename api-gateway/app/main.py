from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes.proxy import router as proxy_router



@asynccontextmanager
async def lifespan(app: FastAPI):

    http_client = httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT)

    app.state.http_client = http_client

    print("Application startup")
    try:
        yield
    finally:
        await app.state.http_client.aclose()

        print("Application shutdown")


app = FastAPI(
    title=settings.APP_NAME, lifespan=lifespan, debug=settings.DEBUG, version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH"],
)

app.include_router(
    proxy_router,
    prefix="/api/v1"
)

@app.get("/")
async def home():
    return {"message": "Backend is running"}


@app.get("/health")
async def health():
    return {"status": "healthy"}
