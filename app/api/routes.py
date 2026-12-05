"""Composition only. Member 2 owns this file; endpoints are split by owner."""
from fastapi import APIRouter

from app.api import health, results, runs, sources
from app.api.schemas import ErrorResponse

router = APIRouter(prefix="/api", responses={
    503: {"model": ErrorResponse, "description": "Database chưa sẵn sàng."},
})
for module in (health, sources, runs, results):
    router.include_router(module.router)
