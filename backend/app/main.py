import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config.database import get_database, init_db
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
        init_db()
        db = get_database()
        ensure_sample_products()
        seed_database(db)
        sync_catalogue_to_inventory(db)
    yield


app = FastAPI(
    title="FreshCart – Shopping Cart & Checkout API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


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
    get_database().command("ping")
    return {
        "success": True,
        "module": "freshcart",
        "database": "mongodb",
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
