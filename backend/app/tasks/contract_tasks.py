"""
Celery tasks for contract analysis with retry logic
"""
import secrets
from datetime import datetime
from typing import Dict, Any, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.tasks.celery_app import celery_app, get_retry_delay
from app.models.database import async_session_maker
from app.models.models import (
    Contract,
    ContractStatus,
    ContractAnalysis,
    Risk,
    RiskSeverity,
    Report,
    User,
)
from app.services import (
    s3_service,
    parser_service,
    email_service,
)
from app.services.ai_service import openai_service, claude_service
from app.utils.retry import (
    LLMError,
    ParsingError,
    NetworkError,
    should_retry,
    classify_exception,
    log_retry_attempt,
    log_retry_exhausted,
)
from app.core.logging import get_logger

logger = get_logger(__name__)

# Maximum retries
MAX_RETRIES = 3


class ContractAnalysisError(Exception):
    """Base exception for contract analysis errors"""
    def __init__(self, message: str, error_type: str = "unknown"):
        self.message = message
        self.error_type = error_type
        super().__init__(message)


async def update_contract_status(
    contract_id: str,
    status: ContractStatus,
    error_message: str = None,
    error_type: str = None,
):
    """Update contract status in database"""
    async with async_session_maker() as session:
        result = await session.execute(
            select(Contract).where(Contract.id == contract_id)
        )
        contract = result.scalar_one_or_none()
        if contract:
            contract.status = status
            contract.error_message = error_message
            if error_type:
                contract.metadata = contract.metadata or {}
                contract.metadata["error_type"] = error_type
            contract.updated_at = datetime.utcnow()
            if status == ContractStatus.COMPLETED:
                contract.processed_at = datetime.utcnow()
            await session.commit()


@celery_app.task(
    bind=True,
    max_retries=MAX_RETRIES,
    autoretry_for=(Exception,),
    retry_backoff=False,  # We handle backoff manually
    retry_jitter=False,
)
def analyze_contract(self, contract_id: str):
    """
    Main task to analyze a contract.
    This orchestrates the entire analysis pipeline with retry logic.
    
    Workflow:
    1. User uploads contract
    2. Create job (task)
    3. Send to queue (Celery)
    4. Worker processes contract
    5. Run AI pipeline
    6. Save report
    7. Send email notification
    
    Retry Policy:
    - 3 retries max
    - Exponential backoff: 1s, 5s, 15s
    - Retry for: LLM failures, Parsing failures, Network issues
    """
    import asyncio
    from app.utils.retry import classify_exception
    
    # Get current retry count
    retry_count = self.request.retries
    
    async def _analyze():
        async with async_session_maker() as session:
            # Get contract
            result = await session.execute(
                select(Contract).where(Contract.id == contract_id)
            )
            contract = result.scalar_one_or_none()
            
            if not contract:
                logger.error("contract_not_found", contract_id=contract_id)
                return {"status": "error", "message": "Contract not found"}
            
            try:
                # Update status to processing
                contract.status = ContractStatus.PROCESSING
                await session.commit()
                
                # ============================================
                # STEP 1: Download PDF from S3
                # ============================================
                logger.info("downloading_contract", contract_id=contract_id)
                try:
                    file_content = await s3_service.download_file(contract.file_url)
                except Exception as e:
                    error_type = classify_exception(e)
                    if error_type == "network":
                        raise NetworkError(f"S3 download failed: {str(e)}")
                    raise
                
                # ============================================
                # STEP 2: Parse PDF with LlamaParse
                # ============================================
                logger.info("parsing_contract", contract_id=contract_id)
                try:
                    parsed = await parser_service.parse_contract(file_content)
                    contract.parsed_text = parsed["text"]
                    await session.commit()
                except Exception as e:
                    error_type = classify_exception(e)
                    if error_type in ("parsing", "network"):
                        raise ParsingError(f"PDF parsing failed: {str(e)}")
                    raise
                
                # ============================================
                # STEP 3: Extract contract structure with GPT-4
                # ============================================
                logger.info("extracting_structure", contract_id=contract_id)
                try:
                    structure = await openai_service.extract_contract_structure(
                        parsed["text"]
                    )
                except Exception as e:
                    error_type = classify_exception(e)
                    if error_type in ("llm", "network"):
                        raise LLMError(f"Structure extraction failed: {str(e)}")
                    raise
                
                # Update contract with extracted data
                contract.property_address = structure.get("property_address")
                await session.commit()
                
                # ============================================
                # STEP 4: Analyze risks with Claude
                # ============================================
                logger.info("analyzing_risks", contract_id=contract_id)
                try:
                    risks = await claude_service.analyze_risks(
                        parsed["text"],
                        structure,
                    )
                except Exception as e:
                    error_type = classify_exception(e)
                    if error_type in ("llm", "network"):
                        raise LLMError(f"Risk analysis failed: {str(e)}")
                    raise
                
                # ============================================
                # STEP 5: Calculate risk score
                # ============================================
                logger.info("calculating_risk_score", contract_id=contract_id)
                try:
                    risk_score = await claude_service.calculate_risk_score(risks)
                except Exception as e:
                    # Use fallback scoring if LLM fails
                    logger.warning("risk_score_calculation_failed_using_fallback", error=str(e))
                    risk_score = _calculate_fallback_risk_score(risks)
                
                # ============================================
                # STEP 6: Create analysis record
                # ============================================
                analysis = ContractAnalysis(
                    contract_id=contract.id,
                    purchase_price=structure.get("purchase_price"),
                    deposit_amount=structure.get("deposit_amount"),
                    deposit_percentage=structure.get("deposit_percentage"),
                    settlement_period=structure.get("settlement_period_days"),
                    clauses=structure.get("special_conditions_summary", []),
                )
                session.add(analysis)
                await session.flush()
                
                # ============================================
                # STEP 7: Store risks
                # ============================================
                for risk_data in risks:
                    risk = Risk(
                        analysis_id=analysis.id,
                        severity=RiskSeverity(risk_data.get("severity", "low")),
                        category=risk_data.get("category", "General"),
                        title=risk_data.get("title", ""),
                        description=risk_data.get("description", ""),
                        recommendation=risk_data.get("recommendation", ""),
                    )
                    session.add(risk)
                
                await session.commit()
                
                # ============================================
                # STEP 8: Generate summary (with fallback)
                # ============================================
                logger.info("generating_summary", contract_id=contract_id)
                try:
                    summary = await openai_service.generate_summary(
                        risks,
                        {"property_address": contract.property_address, **structure}
                    )
                except Exception as e:
                    logger.warning("summary_generation_failed_using_default", error=str(e))
                    summary = _generate_fallback_summary(risks, contract.property_address)
                
                # ============================================
                # STEP 9: Create report
                # ============================================
                report = Report(
                    contract_id=contract.id,
                    user_id=contract.user_id,
                    risk_score=risk_score,
                    summary=summary,
                    share_token=secrets.token_urlsafe(32),
                )
                session.add(report)
                
                # ============================================
                # STEP 10: Mark contract as complete
                # ============================================
                contract.status = ContractStatus.COMPLETED
                contract.processed_at = datetime.utcnow()
                
                await session.commit()
                
                logger.info(
                    "contract_analysis_complete",
                    contract_id=contract_id,
                    risk_score=risk_score,
                    risk_count=len(risks),
                )
                
                # ============================================
                # STEP 11: Queue email notification
                # ============================================
                try:
                    user_result = await session.execute(
                        select(User).where(User.id == contract.user_id)
                    )
                    user = user_result.scalar_one_or_none()
                    
                    if user:
                        # Queue email task (fire and forget)
                        send_notification_email.delay(
                            user_email=user.email,
                            contract_id=contract_id,
                        )
                except Exception as e:
                    # Log but don't fail - email is non-critical
                    logger.error("email_queue_failed", error=str(e))
                
                return {
                    "status": "success",
                    "contract_id": contract_id,
                    "risk_score": risk_score,
                    "risk_count": len(risks),
                }
                
            except (LLMError, ParsingError, NetworkError) as e:
                # Classifiable retryable error
                delay = get_retry_delay(retry_count)
                
                log_retry_attempt(
                    task_name="analyze_contract",
                    contract_id=contract_id,
                    retry_count=retry_count,
                    exc=e,
                    delay=delay,
                )
                
                # Update contract with retry info
                await update_contract_status(
                    contract_id=contract_id,
                    status=ContractStatus.PENDING,  # Back to pending for retry
                    error_message=f"Retry {retry_count + 1}/{MAX_RETRIES}: {str(e)}",
                    error_type=e.__class__.__name__,
                )
                
                # Retry with exponential backoff
                raise self.retry(exc=e, countdown=delay)
                
            except Exception as e:
                # Unknown error - check if we should retry
                error_type = classify_exception(e)
                
                if should_retry(e, retry_count, MAX_RETRIES):
                    delay = get_retry_delay(retry_count)
                    
                    log_retry_attempt(
                        task_name="analyze_contract",
                        contract_id=contract_id,
                        retry_count=retry_count,
                        exc=e,
                        delay=delay,
                    )
                    
                    await update_contract_status(
                        contract_id=contract_id,
                        status=ContractStatus.PENDING,
                        error_message=f"Retry {retry_count + 1}/{MAX_RETRIES}: {str(e)}",
                        error_type=error_type,
                    )
                    
                    raise self.retry(exc=e, countdown=delay)
                else:
                    # Max retries exceeded - mark as failed
                    log_retry_exhausted(
                        task_name="analyze_contract",
                        contract_id=contract_id,
                        total_retries=retry_count,
                        exc=e,
                    )
                    
                    await update_contract_status(
                        contract_id=contract_id,
                        status=ContractStatus.FAILED,
                        error_message=str(e),
                        error_type=error_type,
                    )
                    
                    return {
                        "status": "error",
                        "contract_id": contract_id,
                        "message": str(e),
                        "error_type": error_type,
                    }
    
    # Run async code in sync context
    return asyncio.run(_analyze())


@celery_app.task(
    bind=True,
    max_retries=MAX_RETRIES,
    default_retry_delay=5,
)
def send_notification_email(
    self,
    user_email: str,
    contract_id: str,
):
    """
    Send email notification when analysis is complete.
    
    Email text: "Your contract analysis is ready."
    """
    import asyncio
    
    async def _send():
        try:
            await email_service.send_analysis_ready_email(
                to_email=user_email,
                contract_id=contract_id,
            )
            logger.info(
                "notification_email_sent",
                user_email=user_email,
                contract_id=contract_id,
            )
            return {"status": "success", "email": user_email}
            
        except Exception as e:
            logger.error(
                "notification_email_failed",
                user_email=user_email,
                contract_id=contract_id,
                error=str(e),
            )
            
            # Retry with exponential backoff
            retry_count = self.request.retries
            if retry_count < MAX_RETRIES:
                delay = get_retry_delay(retry_count)
                raise self.retry(exc=e, countdown=delay)
            
            return {"status": "failed", "error": str(e)}
    
    return asyncio.run(_send())


@celery_app.task
def generate_report(contract_id: str):
    """
    Generate a PDF report for a contract.
    (Optional - for PDF download feature)
    """
    logger.info("generating_pdf_report", contract_id=contract_id)
    # TODO: Implement PDF generation with ReportLab or WeasyPrint
    return {"status": "success", "contract_id": contract_id}


# ============================================
# HELPER FUNCTIONS
# ============================================

def _calculate_fallback_risk_score(risks: list) -> int:
    """
    Calculate risk score without LLM (fallback).
    Score: 0-100 (lower is better/safer)
    """
    if not risks:
        return 10  # Very low risk
    
    severity_weights = {"high": 25, "medium": 12, "low": 5}
    
    total_risk = sum(
        severity_weights.get(r.get("severity", "low"), 5)
        for r in risks
    )
    
    # Cap at 100
    return min(100, 10 + total_risk)


def _generate_fallback_summary(risks: list, property_address: str = None) -> str:
    """
    Generate a summary without LLM (fallback).
    """
    if not risks:
        return "This contract appears to be relatively standard with no significant risks identified. However, we always recommend reviewing with a qualified conveyancer before proceeding."
    
    summary = f"This contract has been analyzed and {len(risks)} potential issues were identified. "
    
    high_risks = [r for r in risks if r.get("severity") == "high"]
    if high_risks:
        summary += f"Pay particular attention to {len(high_risks)} high-priority items. "
    
    summary += "Review the detailed findings below and consider consulting with a conveyancer."
    
    return summary
