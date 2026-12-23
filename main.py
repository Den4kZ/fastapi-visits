import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from redis.asyncio import Redis
from redis.exceptions import RedisError


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with Redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        socket_connect_timeout=1,
        socket_timeout=1,
    ) as client:
        app.state.redis = client
        yield


app = FastAPI(title="Счётчик посещений", lifespan=lifespan)


@app.exception_handler(RedisError)
async def redis_error(request: Request, exc: RedisError):
    return JSONResponse(status_code=503, content={"detail": "Redis недоступен"})


@app.get("/")
async def home(request: Request):
    visits = await request.app.state.redis.incr("visits")
    return {"visits": visits}


@app.get("/health")
async def health(request: Request):
    await request.app.state.redis.ping()
    return {"status": "ok"}
