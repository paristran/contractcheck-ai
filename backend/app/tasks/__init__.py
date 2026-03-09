from app.tasks.celery_app import celery_app
from app.tasks.contract_tasks import analyze_contract, generate_report

__all__ = [
    "celery_app",
    "analyze_contract",
    "generate_report",
]
