"""
Contract API endpoints
"""
import hashlib
from typing import List, Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.database import get_db
from app.models.models import Contract, ContractStatus, User
from app.schemas import (
    ContractUploadResponse,
    ContractStatusResponse,
    ContractListResponse,
)
from app.api.deps import get_current_user
from app.services import s3_service
from app.api.v1.payments import verify_payment_for_contract, verify_payment_access
from app.tasks.contract_tasks import analyze_contract
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/contracts", tags=["contracts"])


# ==================== PAYMENT CHECK MIDDLEWARE ====================

async def require_payment(
    user: User,
    db: AsyncSession,
    contract_id: Optional[str] = None,
) -> None:
    """
    Verify user has payment access before allowing analysis.
    
    Raises HTTPException if:
    - No active subscription
    - No payment for contract (if contract_id provided)
    """
    has_access, access_type = await verify_payment_access(db, user.id)
    
    if access_type == "subscription":
        return  # Unlimited access
    
    if contract_id and access_type == "pay_per_use":
        # Check if specific contract is paid for
        paid = await verify_payment_for_contract(db, user.id, UUID(contract_id))
        if not paid:
            raise HTTPException(
                status_code=status.HTTP_402_PAYMENT_REQUIRED,
                detail="Payment required for this contract analysis",
            )
        return
    
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail="Subscription or payment required",
        )


@router.post("/upload", response_model=ContractUploadResponse)
async def upload_contract(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Upload a contract PDF for analysis.
    
    - Validates file type and size
    - Checks for duplicate uploads via file hash
    - Uploads to S3
    - Creates contract record
    - Triggers background analysis job
    """
    # Validate file type
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are accepted",
        )
    
    # Read file content
    content = await file.read()
    file_size = len(content)
    
    # Validate file size
    if file_size > settings.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File size exceeds maximum of {settings.MAX_FILE_SIZE // (1024*1024)}MB",
        )
    
    # Generate file hash for duplicate detection
    file_hash = hashlib.sha256(content).hexdigest()
    
    # Check for duplicates
    existing = await db.execute(
        select(Contract).where(Contract.file_hash == file_hash)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This contract has already been uploaded",
        )
    
    # Reset file pointer for S3 upload
    await file.seek(0)
    
    # Upload to S3
    try:
        file_url, _ = await s3_service.upload_file(
            file=file.file,
            user_id=str(current_user.id),
            file_name=file.filename,
        )
    except Exception as e:
        logger.error("s3_upload_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to upload file",
        )
    
    # Create contract record
    contract = Contract(
        user_id=current_user.id,
        file_name=file.filename,
        file_size=file_size,
        file_hash=file_hash,
        file_url=file_url,
        status=ContractStatus.PENDING,
    )
    db.add(contract)
    await db.commit()
    await db.refresh(contract)
    
    # Check payment access
    has_access, access_type = await verify_payment_access(db, current_user.id)
    
    if access_type == "subscription":
        # Unlimited - trigger analysis immediately
        analyze_contract.delay(str(contract.id))
        message = "Contract uploaded. Analysis has started (unlimited subscription)."
    else:
        # Pay per use - require payment
        message = "Contract uploaded. Payment required before analysis."
    
    logger.info(
        "contract_uploaded",
        contract_id=str(contract.id),
        user_id=str(current_user.id),
        file_name=file.filename,
        access_type=access_type,
    )
    
    return ContractUploadResponse(
        id=contract.id,
        file_name=contract.file_name,
        file_size=contract.file_size,
        status=contract.status.value,
        message=message,
    )


@router.get("/{contract_id}/status", response_model=ContractStatusResponse)
async def get_contract_status(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Get the processing status of a contract.
    """
    result = await db.execute(
        select(Contract).where(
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
    
    # Calculate progress based on status
    progress_map = {
        ContractStatus.PENDING: 0,
        ContractStatus.PROCESSING: 50,
        ContractStatus.COMPLETED: 100,
        ContractStatus.FAILED: 0,
    }
    
    return ContractStatusResponse(
        id=contract.id,
        status=contract.status,
        progress=progress_map.get(contract.status, 0),
        error_message=contract.error_message,
        created_at=contract.created_at,
        processed_at=contract.processed_at,
    )


@router.get("", response_model=List[ContractListResponse])
async def list_contracts(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    List all contracts for the current user.
    """
    result = await db.execute(
        select(Contract)
        .where(Contract.user_id == current_user.id)
        .order_by(Contract.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    contracts = result.scalars().all()
    
    return [
        ContractListResponse(
            id=c.id,
            file_name=c.file_name,
            property_address=c.property_address,
            status=c.status,
            created_at=c.created_at,
        )
        for c in contracts
    ]


@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contract(
    contract_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Delete a contract and its associated data.
    """
    result = await db.execute(
        select(Contract).where(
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
    
    # Delete from S3
    await s3_service.delete_file(contract.file_url)
    
    # Delete from database (cascades to analysis, risks, report)
    await db.delete(contract)
    await db.commit()
    
    logger.info(
        "contract_deleted",
        contract_id=str(contract_id),
        user_id=str(current_user.id),
    )
