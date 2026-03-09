"""
Report API endpoints
"""
import secrets
from typing import List
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.database import get_db
from app.models.models import Contract, Report, Risk, User, ContractAnalysis
from app.schemas import ReportResponse, ReportShareResponse, RiskSchema, FinancialTermsSchema
from app.api.deps import get_current_user, get_current_user_optional
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/{contract_id}", response_model=ReportResponse)
async def get_report(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the full analysis report for a contract.
    """
    # Get contract with all related data
    result = await db.execute(
        select(Contract)
        .options(selectinload(Contract.report))
        .options(selectinload(Contract.analysis).selectinload(ContractAnalysis.risks))
        .where(
            Contract.id == contract_id,
            Contract.user_id == current_user.id,
        )
    )
    contract = result.scalar_one_or_none()
    
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found",
        )
    
    if not contract.report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not yet available. Analysis may still be in progress.",
        )
    
    # Build financial terms
    financial_terms = None
    if contract.analysis:
        financial_terms = FinancialTermsSchema(
            purchase_price=contract.analysis.purchase_price,
            deposit_amount=contract.analysis.deposit_amount,
            deposit_percentage=contract.analysis.deposit_percentage,
            settlement_period=contract.analysis.settlement_period,
            settlement_date=contract.analysis.settlement_date,
        )
    
    # Build risks list
    risks = []
    if contract.analysis and contract.analysis.risks:
        risks = [
            RiskSchema(
                id=risk.id,
                severity=risk.severity,
                category=risk.category,
                title=risk.title,
                description=risk.description,
                recommendation=risk.recommendation,
            )
            for risk in contract.analysis.risks
        ]
    
    return ReportResponse(
        id=contract.report.id,
        contract_id=contract.id,
        risk_score=contract.report.risk_score,
        summary=contract.report.summary,
        property_address=contract.property_address,
        financial_terms=financial_terms,
        risks=risks,
        share_token=contract.report.share_token,
        is_shared=contract.report.is_shared,
        created_at=contract.report.created_at,
    )


@router.get("/shared/{share_token}", response_model=ReportResponse)
async def get_shared_report(
    share_token: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a shared report by share token (no auth required).
    """
    result = await db.execute(
        select(Report)
        .options(
            selectinload(Report.contract).selectinload(
                Contract.analysis
            ).selectinload(ContractAnalysis.risks)
        )
        .where(Report.share_token == share_token, Report.is_shared == True)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared report not found or not publicly accessible",
        )
    
    contract = report.contract
    
    # Build financial terms
    financial_terms = None
    if contract.analysis:
        financial_terms = FinancialTermsSchema(
            purchase_price=contract.analysis.purchase_price,
            deposit_amount=contract.analysis.deposit_amount,
            deposit_percentage=contract.analysis.deposit_percentage,
            settlement_period=contract.analysis.settlement_period,
            settlement_date=contract.analysis.settlement_date,
        )
    
    # Build risks list
    risks = []
    if contract.analysis and contract.analysis.risks:
        risks = [
            RiskSchema(
                id=risk.id,
                severity=risk.severity,
                category=risk.category,
                title=risk.title,
                description=risk.description,
                recommendation=risk.recommendation,
            )
            for risk in contract.analysis.risks
        ]
    
    return ReportResponse(
        id=report.id,
        contract_id=contract.id,
        risk_score=report.risk_score,
        summary=report.summary,
        property_address=contract.property_address,
        financial_terms=financial_terms,
        risks=risks,
        share_token=report.share_token,
        is_shared=report.is_shared,
        created_at=report.created_at,
    )


@router.post("/{report_id}/share", response_model=ReportShareResponse)
async def share_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Generate or update a shareable link for a report.
    """
    result = await db.execute(
        select(Report)
        .join(Report.contract)
        .where(Report.id == report_id, Contract.user_id == current_user.id)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )
    
    # Generate share token if not exists
    if not report.share_token:
        report.share_token = secrets.token_urlsafe(32)
    
    report.is_shared = True
    await db.commit()
    await db.refresh(report)
    
    share_url = f"https://contractcheck.ai/report/shared/{report.share_token}"
    
    logger.info(
        "report_shared",
        report_id=str(report_id),
        user_id=str(current_user.id),
    )
    
    return ReportShareResponse(
        share_url=share_url,
        share_token=report.share_token,
    )


@router.delete("/{report_id}/share", status_code=status.HTTP_204_NO_CONTENT)
async def unshare_report(
    report_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Revoke share access for a report.
    """
    result = await db.execute(
        select(Report)
        .join(Report.contract)
        .where(Report.id == report_id, Contract.user_id == current_user.id)
    )
    report = result.scalar_one_or_none()
    
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )
    
    report.is_shared = False
    await db.commit()
    
    logger.info(
        "report_unshared",
        report_id=str(report_id),
        user_id=str(current_user.id),
    )


@router.get("", response_model=List[ReportResponse])
async def list_reports(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all reports for the current user.
    """
    result = await db.execute(
        select(Report)
        .join(Report.contract)
        .options(selectinload(Report.contract).selectinload(Contract.analysis))
        .where(Contract.user_id == current_user.id)
        .order_by(Report.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    reports = result.scalars().all()
    
    response = []
    for report in reports:
        contract = report.contract
        financial_terms = None
        if contract.analysis:
            financial_terms = FinancialTermsSchema(
                purchase_price=contract.analysis.purchase_price,
                deposit_amount=contract.analysis.deposit_amount,
                deposit_percentage=contract.analysis.deposit_percentage,
                settlement_period=contract.analysis.settlement_period,
                settlement_date=contract.analysis.settlement_date,
            )
        
        response.append(ReportResponse(
            id=report.id,
            contract_id=contract.id,
            risk_score=report.risk_score,
            summary=report.summary,
            property_address=contract.property_address,
            financial_terms=financial_terms,
            risks=[],  # Don't include full risks in list view
            share_token=report.share_token,
            is_shared=report.is_shared,
            created_at=report.created_at,
        ))
    
    return response
