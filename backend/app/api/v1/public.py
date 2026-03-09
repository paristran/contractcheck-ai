"""
Public Report API endpoints (no auth required for SEO-friendly public access)
"""
import secrets
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.database import get_db
from app.models.models import Contract, Report, Risk, ContractAnalysis
from app.schemas import ReportResponse, RiskSchema, FinancialTermsSchema
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/public", tags=["public"])


@router.get("/report/{contract_id}", response_model=ReportResponse)
async def get_public_report(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    """
    Get a public report by contract ID (no auth required).
    Used for SEO-friendly public URLs: /report/{contract_id}
    
    Only returns reports that are marked as shared.
    """
    # Get contract with all related data
    result = await db.execute(
        select(Contract)
        .options(
            selectinload(Contract.report),
            selectinload(Contract.analysis).selectinload(ContractAnalysis.risks),
        )
        .where(
            Contract.id == contract_id,
        )
    )
    contract = result.scalar_one_or_none()
    
    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found",
        )
    
    if not contract.report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not yet available. Analysis may still be in progress.",
        )
    
    # Check if report is publicly shared
    if not contract.report.is_shared:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This report is not publicly shared",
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


@router.get("/report/by-address/{address:path}")
async def get_public_report_by_address(
    address: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Search for public reports by property address.
    Used for SEO discovery when users search for addresses.
    """
    # Search for contracts with matching address
    result = await db.execute(
        select(Contract)
        .options(
            selectinload(Contract.report),
            selectinload(Contract.analysis),
        )
        .where(
            Contract.property_address.ilike(f"%{address}%"),
            Contract.report.has(is_shared=True),
        )
        .limit(10)
    )
    contracts = result.scalars().all()
    
    return {
        "results": [
            {
                "contract_id": str(c.id),
                "property_address": c.property_address,
                "risk_score": c.report.risk_score if c.report else None,
                "created_at": c.report.created_at.isoformat() if c.report else None,
            }
            for c in contracts
            if c.report and c.report.is_shared
        ],
        "query": address,
    }
