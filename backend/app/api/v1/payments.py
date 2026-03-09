"""
Payment API endpoints with Stripe integration
"""
from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Request, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.models.database import get_db
from app.models.models import Payment, PaymentStatus, Contract, User
from app.schemas import (
    PaymentIntentCreate,
    PaymentIntentResponse,
    PaymentConfirmResponse,
)
from app.api.deps import get_current_user
from app.services.stripe_service import stripe_service
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/payments", tags=["payments"])


# ==================== CHECKOUT ENDPOINTS ====================

@router.post("/create-checkout")
async def create_checkout_session(
    request: PaymentIntentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a Stripe Checkout Session for secure hosted payment.
    
    This is the recommended approach for PCI compliance.
    User is redirected to Stripe-hosted checkout page.
    
    Pricing:
    - Single review: $29
    - Unlimited monthly: $49/month
    """
    # Get or create Stripe customer
    if not current_user.stripe_customer_id:
        customer_result = await stripe_service.create_customer(
            email=current_user.email,
            metadata={"user_id": str(current_user.id)},
        )
        current_user.stripe_customer_id = customer_result["customer_id"]
        await db.commit()
    
    # Determine URLs based on plan
    if request.contract_id:
        # Contract-specific checkout
        success_url = f"{settings.FRONTEND_URL}/payment/success?contract_id={request.contract_id}&session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{settings.FRONTEND_URL}/upload?cancelled=true"
    else:
        # General checkout
        success_url = f"{settings.FRONTEND_URL}/payment/success?plan={request.plan}&session_id={{CHECKOUT_SESSION_ID}}"
        cancel_url = f"{settings.FRONTEND_URL}/pricing?cancelled=true"
    
    # Create metadata
    metadata = {
        "user_id": str(current_user.id),
        "plan": request.plan,
    }
    if request.contract_id:
        metadata["contract_id"] = str(request.contract_id)
    
    try:
        # Create checkout session
        session = await stripe_service.create_checkout_session(
            customer_id=current_user.stripe_customer_id,
            plan=request.plan,
            success_url=success_url,
            cancel_url=cancel_url,
            metadata=metadata,
        )
        
        # Create pending payment record
        amount = stripe_service.calculate_price(request.plan)
        payment = Payment(
            user_id=current_user.id,
            contract_id=request.contract_id,
            stripe_customer_id=current_user.stripe_customer_id,
            amount_cents=amount,
            currency="AUD",
            status=PaymentStatus.PENDING,
            metadata={
                "plan": request.plan,
                "checkout_session_id": session["session_id"],
            },
        )
        db.add(payment)
        await db.commit()
        
        logger.info(
            "checkout_session_created_for_user",
            user_id=str(current_user.id),
            plan=request.plan,
            session_id=session["session_id"],
        )
        
        return {
            "checkout_url": session["session_url"],
            "session_id": session["session_id"],
        }
        
    except Exception as e:
        logger.error("checkout_creation_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create checkout session",
        )


@router.get("/verify-session/{session_id}")
async def verify_checkout_session(
    session_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Verify a checkout session after redirect from Stripe.
    Returns payment status and updates database.
    """
    try:
        session = await stripe_service.get_checkout_session(session_id)
        
        # Check payment status
        if session["payment_status"] == "paid":
            # Find and update payment record
            result = await db.execute(
                select(Payment).where(
                    Payment.metadata["checkout_session_id"].as_string() == session_id
                )
            )
            payment = result.scalar_one_or_none()
            
            if payment and payment.status != PaymentStatus.SUCCEEDED:
                payment.status = PaymentStatus.SUCCEEDED
                payment.stripe_payment_intent_id = session.get("payment_intent")
                payment.updated_at = datetime.utcnow()
                await db.commit()
                
                logger.info(
                    "payment_verified_via_session",
                    payment_id=str(payment.id),
                    session_id=session_id,
                )
            
            return {
                "status": "paid",
                "plan": session["metadata"].get("plan"),
                "contract_id": session["metadata"].get("contract_id"),
                "amount": session["amount_total"],
            }
        else:
            return {
                "status": session["payment_status"],
                "plan": session["metadata"].get("plan"),
            }
            
    except Exception as e:
        logger.error("session_verification_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Failed to verify session",
        )


# ==================== LEGACY PAYMENT INTENT ENDPOINTS ====================

@router.post("/create", response_model=PaymentIntentResponse)
async def create_payment(
    request: PaymentIntentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a Stripe payment intent for custom payment flow.
    
    Note: Prefer /create-checkout for PCI compliance.
    """
    amount = stripe_service.calculate_price(request.plan)
    
    # Create or get Stripe customer
    if not current_user.stripe_customer_id:
        customer_result = await stripe_service.create_customer(
            email=current_user.email,
            metadata={"user_id": str(current_user.id)},
        )
        current_user.stripe_customer_id = customer_result["customer_id"]
        await db.commit()
    
    # Create metadata
    metadata = {
        "user_id": str(current_user.id),
        "plan": request.plan,
    }
    if request.contract_id:
        metadata["contract_id"] = str(request.contract_id)
    
    try:
        intent = await stripe_service.create_payment_intent(
            amount_cents=amount,
            customer_id=current_user.stripe_customer_id,
            metadata=metadata,
        )
    except Exception as e:
        logger.error("payment_intent_creation_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create payment intent",
        )
    
    # Create payment record
    payment = Payment(
        user_id=current_user.id,
        contract_id=request.contract_id,
        stripe_payment_intent_id=intent["payment_intent_id"],
        stripe_customer_id=current_user.stripe_customer_id,
        amount_cents=amount,
        currency="AUD",
        status=PaymentStatus.PENDING,
        metadata={"plan": request.plan},
    )
    db.add(payment)
    await db.commit()
    
    logger.info(
        "payment_intent_created",
        payment_id=str(payment.id),
        user_id=str(current_user.id),
        amount=amount,
    )
    
    return PaymentIntentResponse(**intent)


@router.post("/confirm", response_model=PaymentConfirmResponse)
async def confirm_payment(
    request: dict,  # { payment_intent_id: str }
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Confirm a payment after client-side success.
    Verifies with Stripe and updates database.
    """
    payment_intent_id = request.get("payment_intent_id")
    if not payment_intent_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="payment_intent_id required",
        )
    
    # Get payment intent from Stripe
    try:
        intent = await stripe_service.get_payment_intent(payment_intent_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Payment intent not found",
        )
    
    # Get local payment record
    result = await db.execute(
        select(Payment).where(Payment.stripe_payment_intent_id == payment_intent_id)
    )
    payment = result.scalar_one_or_none()
    
    if not payment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Payment record not found",
        )
    
    # Verify ownership
    if payment.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to confirm this payment",
        )
    
    # Update payment status based on Stripe status
    if intent["status"] == "succeeded":
        payment.status = PaymentStatus.SUCCEEDED
    else:
        payment.status = PaymentStatus.FAILED
    
    await db.commit()
    
    logger.info(
        "payment_confirmed",
        payment_id=str(payment.id),
        status=payment.status,
    )
    
    return PaymentConfirmResponse(
        success=payment.status == PaymentStatus.SUCCEEDED,
        message="Payment confirmed successfully" if payment.status == PaymentStatus.SUCCEEDED else "Payment failed",
    )


# ==================== SUBSCRIPTION ENDPOINTS ====================

@router.get("/subscription/status")
async def get_subscription_status(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Check if user has active unlimited subscription.
    """
    if not current_user.stripe_customer_id:
        return {"has_subscription": False, "status": None}
    
    has_subscription = await stripe_service.has_active_subscription(
        current_user.stripe_customer_id
    )
    
    return {
        "has_subscription": has_subscription,
        "status": "active" if has_subscription else None,
    }


@router.post("/portal")
async def create_customer_portal(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Create a customer portal session for managing subscriptions.
    """
    if not current_user.stripe_customer_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No Stripe customer found",
        )
    
    try:
        portal = await stripe_service.create_customer_portal_session(
            customer_id=current_user.stripe_customer_id,
            return_url=f"{settings.FRONTEND_URL}/dashboard",
        )
        
        return {"portal_url": portal["portal_url"]}
        
    except Exception as e:
        logger.error("portal_creation_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create portal session",
        )


# ==================== WEBHOOK ENDPOINT ====================

@router.post("/webhook")
async def stripe_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    db: AsyncSession = Depends(get_db),
):
    """
    Handle Stripe webhook events.
    
    SECURITY: Webhook signature is verified to prevent spoofing.
    
    Events handled:
    - checkout.session.completed: Payment via checkout
    - payment_intent.succeeded: Payment via intent
    - payment_intent.payment_failed: Failed payment
    - customer.subscription.created: New subscription
    - customer.subscription.updated: Subscription change
    - customer.subscription.deleted: Subscription cancelled
    """
    # Get raw body and signature
    payload = await request.body()
    signature = request.headers.get("stripe-signature")
    
    if not signature:
        logger.error("webhook_missing_signature")
        raise HTTPException(status_code=400, detail="Missing signature")
    
    # Verify signature
    try:
        event = stripe_service.verify_webhook_signature(payload, signature)
    except ValueError as e:
        logger.error("webhook_signature_invalid", error=str(e))
        raise HTTPException(status_code=400, detail="Invalid signature")
    
    event_type = event["type"]
    data = event["data"]["object"]
    
    logger.info(
        "stripe_webhook_received",
        event_type=event_type,
        event_id=event["id"],
    )
    
    # Handle different event types
    try:
        if event_type == "checkout.session.completed":
            await _handle_checkout_completed(db, data)
        
        elif event_type == "payment_intent.succeeded":
            await _handle_payment_succeeded(db, data)
        
        elif event_type == "payment_intent.payment_failed":
            await _handle_payment_failed(db, data)
        
        elif event_type == "customer.subscription.created":
            await _handle_subscription_created(db, data)
        
        elif event_type == "customer.subscription.updated":
            await _handle_subscription_updated(db, data)
        
        elif event_type == "customer.subscription.deleted":
            await _handle_subscription_deleted(db, data)
        
        else:
            logger.info("webhook_event_ignored", event_type=event_type)
    
    except Exception as e:
        logger.error("webhook_handling_failed", event_type=event_type, error=str(e))
        # Still return 200 to acknowledge receipt
        # We don't want Stripe to retry
        return {"status": "acknowledged", "error": str(e)}
    
    return {"status": "success"}


# ==================== WEBHOOK HANDLERS ====================

async def _handle_checkout_completed(db: AsyncSession, data: dict):
    """Handle checkout.session.completed event"""
    session_id = data["id"]
    metadata = data.get("metadata", {})
    user_id = metadata.get("user_id")
    plan = metadata.get("plan")
    contract_id = metadata.get("contract_id")
    
    # Find and update payment record
    result = await db.execute(
        select(Payment).where(
            Payment.metadata["checkout_session_id"].as_string() == session_id
        )
    )
    payment = result.scalar_one_or_none()
    
    if payment:
        payment.status = PaymentStatus.SUCCEEDED
        payment.stripe_payment_intent_id = data.get("payment_intent")
        payment.updated_at = datetime.utcnow()
        await db.commit()
        
        logger.info(
            "checkout_payment_succeeded",
            payment_id=str(payment.id),
            session_id=session_id,
        )
        
        # If for a contract, trigger analysis
        if contract_id and plan == "single":
            from app.tasks.contract_tasks import analyze_contract
            analyze_contract.delay(contract_id)
            logger.info("analysis_triggered_after_payment", contract_id=contract_id)
    else:
        # Create new payment record if not found
        if user_id:
            amount = stripe_service.calculate_price(plan)
            payment = Payment(
                user_id=UUID(user_id),
                contract_id=UUID(contract_id) if contract_id else None,
                stripe_customer_id=data.get("customer"),
                stripe_payment_intent_id=data.get("payment_intent"),
                amount_cents=amount,
                currency="AUD",
                status=PaymentStatus.SUCCEEDED,
                metadata=metadata,
            )
            db.add(payment)
            await db.commit()
            
            logger.info(
                "checkout_payment_created",
                payment_id=str(payment.id),
                session_id=session_id,
            )


async def _handle_payment_succeeded(db: AsyncSession, data: dict):
    """Handle payment_intent.succeeded event"""
    payment_intent_id = data["id"]
    
    result = await db.execute(
        select(Payment).where(Payment.stripe_payment_intent_id == payment_intent_id)
    )
    payment = result.scalar_one_or_none()
    
    if payment:
        payment.status = PaymentStatus.SUCCEEDED
        await db.commit()
        
        logger.info(
            "payment_succeeded_via_webhook",
            payment_id=str(payment.id),
        )
        
        # Trigger analysis if for contract
        metadata = data.get("metadata", {})
        contract_id = metadata.get("contract_id")
        if contract_id:
            from app.tasks.contract_tasks import analyze_contract
            analyze_contract.delay(contract_id)


async def _handle_payment_failed(db: AsyncSession, data: dict):
    """Handle payment_intent.payment_failed event"""
    payment_intent_id = data["id"]
    
    result = await db.execute(
        select(Payment).where(Payment.stripe_payment_intent_id == payment_intent_id)
    )
    payment = result.scalar_one_or_none()
    
    if payment:
        payment.status = PaymentStatus.FAILED
        await db.commit()
        
        logger.info(
            "payment_failed_via_webhook",
            payment_id=str(payment.id),
        )


async def _handle_subscription_created(db: AsyncSession, data: dict):
    """Handle customer.subscription.created event"""
    subscription_id = data["id"]
    customer_id = data.get("customer")
    metadata = data.get("metadata", {})
    user_id = metadata.get("user_id")
    
    # Update user subscription status
    if user_id:
        result = await db.execute(
            select(User).where(User.id == UUID(user_id))
        )
        user = result.scalar_one_or_none()
        
        if user:
            user.subscription_status = "active"
            user.stripe_customer_id = customer_id
            await db.commit()
            
            logger.info(
                "subscription_created",
                user_id=user_id,
                subscription_id=subscription_id,
            )


async def _handle_subscription_updated(db: AsyncSession, data: dict):
    """Handle customer.subscription.updated event"""
    subscription_id = data["id"]
    status = data.get("status")
    customer_id = data.get("customer")
    
    # Update user subscription status
    result = await db.execute(
        select(User).where(User.stripe_customer_id == customer_id)
    )
    user = result.scalar_one_or_none()
    
    if user:
        user.subscription_status = status
        await db.commit()
        
        logger.info(
            "subscription_updated",
            user_id=str(user.id),
            subscription_id=subscription_id,
            status=status,
        )


async def _handle_subscription_deleted(db: AsyncSession, data: dict):
    """Handle customer.subscription.deleted event"""
    subscription_id = data["id"]
    customer_id = data.get("customer")
    
    result = await db.execute(
        select(User).where(User.stripe_customer_id == customer_id)
    )
    user = result.scalar_one_or_none()
    
    if user:
        user.subscription_status = "inactive"
        await db.commit()
        
        logger.info(
            "subscription_deleted",
            user_id=str(user.id),
            subscription_id=subscription_id,
        )


# ==================== PAYMENT VERIFICATION HELPER ====================

async def verify_payment_for_contract(
    db: AsyncSession,
    user_id: UUID,
    contract_id: UUID,
) -> bool:
    """
    Verify user has paid for a specific contract or has active subscription.
    
    Returns True if:
    - User has active subscription, OR
    - User has successful payment for this contract
    """
    # Check for active subscription
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user and user.subscription_status == "active":
        return True
    
    # Check for successful payment for this contract
    result = await db.execute(
        select(Payment).where(
            Payment.user_id == user_id,
            Payment.contract_id == contract_id,
            Payment.status == PaymentStatus.SUCCEEDED,
        )
    )
    payment = result.scalar_one_or_none()
    
    return payment is not None


async def verify_payment_access(
    db: AsyncSession,
    user_id: UUID,
) -> tuple[bool, str]:
    """
    Verify user has payment access (subscription or can pay per use).
    
    Returns:
        (has_access, access_type)
        - (True, "subscription") - Has unlimited subscription
        - (True, "pay_per_use") - Can pay per contract
        - (False, "none") - No payment method
    """
    result = await db.execute(
        select(User).where(User.id == user_id)
    )
    user = result.scalar_one_or_none()
    
    if user and user.subscription_status == "active":
        return (True, "subscription")
    
    if user and user.stripe_customer_id:
        return (True, "pay_per_use")
    
    return (False, "none")
