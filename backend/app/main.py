import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config.database import (
    get_database,
    init_db,
    load_mock_snapshot,
    mongomock_snapshot_path,
    save_mock_snapshot,
    uses_mongomock_fallback,
)
from .product_seed import ensure_sample_products
from .routes import (
    address_routes,
    admin_routes,
    auth_routes,
    cart_routes,
    checkout_routes,
    inventory_routes,
    order_routes,
    product_routes,
)
from .seed import seed_database
from .services.inventory_service import sync_catalogue_to_inventory


@asynccontextmanager
async def lifespan(_app: FastAPI):
    if "pytest" not in sys.modules:
        db = get_database()
        if uses_mongomock_fallback():
            load_mock_snapshot(db, mongomock_snapshot_path())
        init_db()
        ensure_sample_products()
        seed_database(db)
        sync_catalogue_to_inventory(db)
        if uses_mongomock_fallback():
            save_mock_snapshot(db, mongomock_snapshot_path())
    yield


app = FastAPI(
    title="FreshCart – Shopping Cart & Checkout API",
    version="1.0.0",
    lifespan=lifespan,
)

def _allowed_origins() -> list[str]:
    origins = [
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ]
    for env_key in ("VERCEL_URL", "VERCEL_BRANCH_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
        host = os.getenv(env_key, "").strip()
        if host:
            url = host if host.startswith("http") else f"https://{host}"
            if url not in origins:
                origins.append(url)
    return origins


app.add_middleware(
    CORSMiddleware,
    allow_origins=_allowed_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def persist_mock_mutations(request: Request, call_next):
    response = await call_next(request)
    if (
        uses_mongomock_fallback()
        and request.method in {"POST", "PUT", "PATCH", "DELETE"}
        and response.status_code < 400
    ):
        save_mock_snapshot(get_database(), mongomock_snapshot_path())
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"success": False, "message": str(exc.detail)},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, exc: RequestValidationError):
    first_error = exc.errors()[0] if exc.errors() else {}
    msg = first_error.get("msg", "Invalid request payload.")
    return JSONResponse(
        status_code=400,
        content={"success": False, "message": msg},
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(_request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"success": False, "message": f"Server error: {str(exc)}"},
    )


@app.get("/api/health")
def health_check():
    if not uses_mongomock_fallback():
        get_database().command("ping")
    return {
        "success": True,
        "module": "freshcart",
        "database": "mongomock" if uses_mongomock_fallback() else "mongodb",
        "status": "ok",
    }


app.include_router(cart_routes.router)
app.include_router(address_routes.router)
app.include_router(checkout_routes.router)
app.include_router(auth_routes.router)
app.include_router(order_routes.router)
app.include_router(product_routes.router)
app.include_router(admin_routes.router)
app.include_router(inventory_routes.router)

