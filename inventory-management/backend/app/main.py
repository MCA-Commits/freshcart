import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pymongo import MongoClient
from pymongo.database import Database

from app.database import create_indexes, create_mongo_client, get_database_name
from app.routes import router
from app.seed import seed_sample_data

load_dotenv()


def create_app(
    database: Database[dict[str, Any]] | None = None,
    seed_samples: bool | None = None,
) -> FastAPI:
    mongo_client: MongoClient[dict[str, Any]] | None = None
    if database is None:
        mongo_client = create_mongo_client()
        database = mongo_client[get_database_name()]

    should_seed_samples = (
        seed_samples
        if seed_samples is not None
        else os.getenv("SEED_SAMPLE_DATA", "true").strip().lower() not in {"0", "false", "no"}
    )

    @asynccontextmanager
    async def lifespan(application: FastAPI) -> AsyncIterator[None]:
        try:
            if mongo_client is not None:
                mongo_client.admin.command("ping")
            create_indexes(database)
            if should_seed_samples:
                seed_sample_data(database)
            yield
        finally:
            if mongo_client is not None:
                mongo_client.close()

    application = FastAPI(
        title="FreshCart Inventory API",
        version="1.0.0",
        lifespan=lifespan,
    )
    application.state.database = database

    origins = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173,http://localhost:5174,http://127.0.0.1:5174,http://localhost:5175,http://127.0.0.1:5175",
        ).split(",")
        if origin.strip()
    ]
    application.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type"],
    )
    application.include_router(router)

    @application.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    return application


app = create_app()
