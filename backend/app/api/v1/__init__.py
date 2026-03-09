from fastapi import APIRouter
from app.api.v1.contracts import router as contracts_router
from app.api.v1.reports import router as reports_router
from app.api.v1.payments import router as payments_router
from app.api.v1.auth import router as auth_router
from app.api.v1.public import router as public_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(contracts_router)
api_router.include_router(reports_router)
api_router.include_router(payments_router)
api_router.include_router(public_router)
