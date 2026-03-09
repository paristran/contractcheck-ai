"""
Stripe payment service with secure checkout integration
"""
from typing import Dict, Any, Optional
import stripe
from stripe import StripeError
import hashlib
import hmac
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Initialize Stripe
stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    """Service for Stripe payment operations with security best practices"""
    
    def __init__(self):
        self.price_single = settings.STRIPE_PRICE_SINGLE
        self.price_unlimited = settings.STRIPE_PRICE_UNLIMITED
        self.webhook_secret = settings.STRIPE_WEBHOOK_SECRET
    
    # ==================== CUSTOMER MANAGEMENT ====================
    
    async def create_customer(
        self,
        email: str,
        name: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create a Stripe customer
        """
        try:
            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata=metadata or {},
            )
            
            logger.info("customer_created", customer_id=customer.id, email=email)
            return {"customer_id": customer.id, "email": email}
            
        except StripeError as e:
            logger.error("customer_creation_failed", error=str(e))
            raise
    
    async def get_customer(self, customer_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve customer details"""
        try:
            customer = stripe.Customer.retrieve(customer_id)
            return {
                "id": customer.id,
                "email": customer.email,
                "name": customer.name,
                "created": customer.created,
            }
        except StripeError as e:
            logger.error("customer_retrieval_failed", error=str(e))
            return None
    
    # ==================== CHECKOUT SESSIONS ====================
    
    async def create_checkout_session(
        self,
        customer_id: str,
        plan: str,
        success_url: str,
        cancel_url: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create a Stripe Checkout Session for secure hosted payment.
        
        Args:
            customer_id: Stripe customer ID
            plan: "single" or "unlimited"
            success_url: URL to redirect after successful payment
            cancel_url: URL to redirect if user cancels
            metadata: Additional metadata to attach
            
        Returns:
            Dict with session_url and session_id
        """
        try:
            # Determine price based on plan
            if plan == "unlimited":
                mode = "subscription"
                line_items = [{
                    "price": self.price_unlimited,
                    "quantity": 1,
                }]
            else:  # single
                mode = "payment"
                line_items = [{
                    "price": self.price_single,
                    "quantity": 1,
                }]
            
            session = stripe.checkout.Session.create(
                customer=customer_id,
                mode=mode,
                line_items=line_items,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata=metadata or {},
                # Security options
                payment_intent_data={
                    "metadata": metadata or {},
                    "capture_method": "automatic",  # Auto-capture on success
                } if mode == "payment" else None,
                subscription_data={
                    "metadata": metadata or {},
                } if mode == "subscription" else None,
                # Additional security
                allow_promotion_codes=True,
                billing_address_collection="required",
                customer_update={
                    "address": "auto",
                    "name": "auto",
                },
            )
            
            logger.info(
                "checkout_session_created",
                session_id=session.id,
                plan=plan,
                customer_id=customer_id,
            )
            
            return {
                "session_url": session.url,
                "session_id": session.id,
            }
            
        except StripeError as e:
            logger.error("checkout_session_creation_failed", error=str(e))
            raise
    
    async def get_checkout_session(self, session_id: str) -> Dict[str, Any]:
        """Retrieve checkout session details"""
        try:
            session = stripe.checkout.Session.retrieve(session_id)
            return {
                "id": session.id,
                "status": session.status,
                "payment_status": session.payment_status,
                "customer": session.customer,
                "subscription": session.subscription,
                "payment_intent": session.payment_intent,
                "amount_total": session.amount_total,
                "metadata": session.metadata,
            }
        except StripeError as e:
            logger.error("checkout_session_retrieval_failed", error=str(e))
            raise
    
    # ==================== PAYMENT INTENTS ====================
    
    async def create_payment_intent(
        self,
        amount_cents: int,
        customer_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Create a Stripe payment intent (for custom payment flow)
        """
        try:
            intent = stripe.PaymentIntent.create(
                amount=amount_cents,
                currency="aud",
                customer=customer_id,
                metadata=metadata or {},
                automatic_payment_methods={"enabled": True},
                # Security: capture automatically
                capture_method="automatic",
            )
            
            logger.info(
                "payment_intent_created",
                intent_id=intent.id,
                amount=amount_cents,
            )
            
            return {
                "client_secret": intent.client_secret,
                "payment_intent_id": intent.id,
                "amount": intent.amount,
                "currency": intent.currency,
            }
            
        except StripeError as e:
            logger.error("payment_intent_creation_failed", error=str(e))
            raise
    
    async def get_payment_intent(self, payment_intent_id: str) -> Dict[str, Any]:
        """Retrieve a payment intent by ID"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {
                "id": intent.id,
                "status": intent.status,
                "amount": intent.amount,
                "customer": intent.customer,
                "metadata": intent.metadata,
            }
        except StripeError as e:
            logger.error("payment_intent_retrieval_failed", error=str(e))
            raise
    
    # ==================== SUBSCRIPTIONS ====================
    
    async def create_subscription(
        self,
        customer_id: str,
        price_id: str,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Create a subscription for unlimited plan"""
        try:
            subscription = stripe.Subscription.create(
                customer=customer_id,
                items=[{"price": price_id}],
                metadata=metadata or {},
                payment_behavior="default_incomplete",
                expand=["latest_invoice.payment_intent"],
            )
            
            logger.info(
                "subscription_created",
                subscription_id=subscription.id,
                customer_id=customer_id,
            )
            
            return {
                "subscription_id": subscription.id,
                "client_secret": subscription.latest_invoice.payment_intent.client_secret,
                "status": subscription.status,
            }
            
        except StripeError as e:
            logger.error("subscription_creation_failed", error=str(e))
            raise
    
    async def get_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """Retrieve subscription details"""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            return {
                "id": subscription.id,
                "status": subscription.status,
                "current_period_start": subscription.current_period_start,
                "current_period_end": subscription.current_period_end,
                "cancel_at_period_end": subscription.cancel_at_period_end,
                "customer": subscription.customer,
            }
        except StripeError as e:
            logger.error("subscription_retrieval_failed", error=str(e))
            raise
    
    async def cancel_subscription(
        self,
        subscription_id: str,
        immediately: bool = False,
    ) -> Dict[str, Any]:
        """Cancel a subscription"""
        try:
            if immediately:
                subscription = stripe.Subscription.delete(subscription_id)
            else:
                subscription = stripe.Subscription.modify(
                    subscription_id,
                    cancel_at_period_end=True,
                )
            
            logger.info(
                "subscription_cancelled",
                subscription_id=subscription_id,
                immediately=immediately,
            )
            
            return {
                "id": subscription.id,
                "status": subscription.status,
                "cancel_at_period_end": subscription.cancel_at_period_end,
            }
            
        except StripeError as e:
            logger.error("subscription_cancellation_failed", error=str(e))
            raise
    
    async def has_active_subscription(self, customer_id: str) -> bool:
        """Check if customer has active subscription"""
        try:
            subscriptions = stripe.Subscription.list(
                customer=customer_id,
                status="active",
                limit=1,
            )
            return len(subscriptions.data) > 0
        except StripeError:
            return False
    
    # ==================== CUSTOMER PORTAL ====================
    
    async def create_customer_portal_session(
        self,
        customer_id: str,
        return_url: str,
    ) -> Dict[str, Any]:
        """
        Create a customer portal session for self-service.
        Allows customers to manage subscriptions, payment methods, etc.
        """
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            
            return {
                "portal_url": session.url,
            }
            
        except StripeError as e:
            logger.error("portal_session_creation_failed", error=str(e))
            raise
    
    # ==================== WEBHOOK HANDLING ====================
    
    def verify_webhook_signature(
        self,
        payload: bytes,
        signature: str,
    ) -> stripe.Event:
        """
        Verify and parse Stripe webhook signature.
        
        SECURITY: Always verify signatures to prevent spoofing.
        
        Args:
            payload: Raw request body (bytes)
            signature: Stripe-Signature header value
            
        Returns:
            Verified Stripe Event object
            
        Raises:
            ValueError: If signature verification fails
        """
        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                self.webhook_secret,
            )
            
            logger.info(
                "webhook_verified",
                event_id=event.id,
                event_type=event.type,
            )
            
            return event
            
        except stripe.SignatureVerificationError as e:
            logger.error(
                "webhook_signature_invalid",
                error=str(e),
            )
            raise ValueError("Invalid webhook signature")
        except Exception as e:
            logger.error(
                "webhook_verification_failed",
                error=str(e),
            )
            raise ValueError("Webhook verification failed")
    
    # ==================== UTILITY METHODS ====================
    
    def calculate_price(self, plan: str) -> int:
        """Get price in cents for a plan"""
        prices = {
            "single": settings.PRICE_SINGLE_REVIEW,  # 2900 = $29.00
            "unlimited": settings.PRICE_UNLIMITED_MONTHLY,  # 4900 = $49.00
        }
        return prices.get(plan, settings.PRICE_SINGLE_REVIEW)
    
    def format_amount(self, amount_cents: int) -> str:
        """Format amount for display"""
        return f"${amount_cents / 100:.2f}"


# Singleton instance
stripe_service = StripeService()
