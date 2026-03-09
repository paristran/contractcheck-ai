# Stripe Payment Integration - ContractCheck AI

## Overview

Secure payment integration using Stripe Checkout for PCI compliance.

## Pricing

| Plan | Price | Description |
|------|-------|-------------|
| Single Review | $29 | One-time contract analysis |
| Unlimited | $49/month | Unlimited contract reviews |

## Architecture

```
User clicks "Pay" 
    ↓
Create Checkout Session (backend)
    ↓
Redirect to Stripe Checkout (frontend)
    ↓
User completes payment
    ↓
Stripe redirects to /payment/success?session_id=xxx
    ↓
Verify session (backend)
    ↓
Update database
    ↓
Trigger contract analysis
```

## Security Features

1. **Webhook Signature Verification** - All webhooks verified with Stripe signing secret
2. **Server-side Session Validation** - Sessions verified on backend before allowing analysis
3. **No Card Data Handling** - Stripe Checkout handles all payment processing (PCI compliant)
4. **Idempotency Keys** - Prevents duplicate charges
5. **HTTPS Only** - All API calls over HTTPS

## API Endpoints

### POST /api/v1/payments/create-checkout
Create a Stripe Checkout session.

**Request:**
```json
{
  "plan": "single" | "unlimited",
  "contract_id": "optional-uuid"
}
```

**Response:**
```json
{
  "checkout_url": "https://checkout.stripe.com/...",
  "session_id": "cs_xxx"
}
```

### GET /api/v1/payments/verify-session/{session_id}
Verify payment after Stripe redirect.

**Response:**
```json
{
  "status": "paid",
  "plan": "single",
  "contract_id": "uuid",
  "amount": 2900
}
```

### GET /api/v1/payments/subscription/status
Check if user has active subscription.

**Response:**
```json
{
  "has_subscription": true,
  "status": "active"
}
```

### POST /api/v1/payments/portal
Create customer portal session for subscription management.

### POST /api/v1/payments/webhook
Handle Stripe webhook events.

## Database Schema

### payments table
```sql
CREATE TABLE payments (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    contract_id UUID REFERENCES contracts(id),
    
    -- Stripe references
    stripe_payment_intent_id VARCHAR(255),
    stripe_customer_id VARCHAR(255),
    stripe_subscription_id VARCHAR(255),
    
    -- Payment details
    amount_cents INTEGER NOT NULL,
    currency VARCHAR(3) DEFAULT 'AUD',
    status VARCHAR(50) DEFAULT 'pending',
    
    -- Metadata
    metadata JSONB,
    
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);
```

## Environment Variables

### Backend (.env)
```bash
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx
STRIPE_PRICE_SINGLE=price_xxx
STRIPE_PRICE_UNLIMITED=price_xxx
FRONTEND_URL=http://localhost:3000
```

### Frontend (.env.local)
```bash
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_xxx
NEXT_PUBLIC_STRIPE_PRICE_SINGLE=price_xxx
NEXT_PUBLIC_STRIPE_PRICE_UNLIMITED=price_xxx
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Frontend Usage

```typescript
import { redirectToCheckout } from '@/lib/stripe';

// Single contract review
await redirectToCheckout('single', contractId);

// Unlimited subscription
await redirectToCheckout('unlimited');
```

## Stripe Dashboard Setup

1. **Create Products**
   - Single Review: $29 (one-time)
   - Unlimited: $49/month (subscription)

2. **Get Price IDs**
   - Copy price IDs from Stripe Dashboard
   - Add to environment variables

3. **Configure Webhook**
   - Endpoint: `https://your-domain.com/api/v1/payments/webhook`
   - Events to listen:
     - `checkout.session.completed`
     - `payment_intent.succeeded`
     - `payment_intent.payment_failed`
     - `customer.subscription.created`
     - `customer.subscription.updated`
     - `customer.subscription.deleted`

4. **Copy Webhook Secret**
   - Add `STRIPE_WEBHOOK_SECRET` to environment

## Testing

### Test Cards
- **Success:** 4242 4242 4242 4242
- **Decline:** 4000 0000 0000 0002
- **3D Secure:** 4000 0025 0000 3155

### Local Webhook Testing
```bash
# Install Stripe CLI
stripe login

# Forward webhooks to local server
stripe listen --forward-to localhost:8000/api/v1/payments/webhook
```

## Flow Diagrams

### Pay Per Use Flow
```
1. User uploads contract
2. Contract saved (status: PENDING)
3. User redirected to payment page
4. User pays $29
5. Webhook received → payment status: SUCCEEDED
6. Analysis triggered automatically
7. User redirected to processing page
```

### Subscription Flow
```
1. User subscribes ($49/month)
2. User subscription_status → "active"
3. User uploads contract
4. Analysis triggered immediately (no payment required)
5. Contract processed
```

## Error Handling

- **Payment Required (402):** User needs to pay
- **Payment Failed:** Card declined or error
- **Session Expired:** Checkout session timed out
- **Webhook Failed:** Signature verification failed

## Monitoring

All payment events are logged:
- `checkout_session_created`
- `payment_verified`
- `payment_succeeded_via_webhook`
- `payment_failed_via_webhook`
- `subscription_created`
- `subscription_cancelled`

## Refunds

Handled via Stripe Dashboard or API:
```python
stripe.Refund.create(payment_intent="pi_xxx")
```

## Support

For payment issues:
1. Check Stripe Dashboard for transaction status
2. Verify webhook delivery in Dashboard
3. Check application logs for errors
4. Contact Stripe Support for payment issues
