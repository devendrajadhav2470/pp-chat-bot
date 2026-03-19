from fastapi import APIRouter

from api.routes import generator

router = APIRouter()
router.include_router(generator.router, tags=["generator"], prefix="/v1")
