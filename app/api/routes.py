"""Composition only. Member 2 owns this file; endpoints are split by owner."""
from fastapi import APIRouter

from app.api import health, results, runs, sources

router = APIRouter(prefix="/api")
for module in (health, sources, runs, results):
    router.include_router(module.router)
