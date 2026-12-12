"""Runs Module 5 on its own. The team's main app only needs the include_router line."""
from fastapi import FastAPI

from .router import router

app = FastAPI(title="FreshCart - Admin Dashboard")
app.include_router(router)
