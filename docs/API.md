# ContractCheck AI - API Documentation

> RESTful API documentation for ContractCheck AI

---

## 📍 Base URL

```
Production: https://api.contractcheck.ai
Development: http://localhost:8000
```

---

## 🔐 Authentication

All API endpoints require authentication via JWT tokens provided by Supabase Auth.

### Headers

```http
Authorization: Bearer <your_jwt_token>
Content-Type: application/json
```

---

## 📚 Endpoints

### Authentication

#### POST /api/v1/auth/register
Register a new user account.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!",
  "full_name": "John Smith"
}
```

**Response:** `201 Created`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Smith",
  "created_at": "2026-03-07T00:00:00Z"
}
```

---

#### POST /api/v1/auth/login
Authenticate and receive JWT token.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "SecurePass123!"
}
```

**Response:** `200 OK`
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400,
  "user": {
    "id": "550e8400-e29b-41d4-a716-446655440000",
    "email": "user@example.com",
    "full_name": "John Smith"
  }
}
```

---

### Contracts

#### POST /api/v1/contracts/upload
Upload a Contract of Sale PDF.

**Request:** `multipart/form-data`
```
file: <PDF file>
```

**Response:** `201 Created`
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "file_name": "contract_of_sale.pdf",
  "file_size": 1024000,
  "status": "pending",
  "is_duplicate": false,
  "created_at": "2026-03-07T00:00:00Z"
}
```

**Error Response:** `400 Bad Request`
```json
{
  "error": "duplicate_contract",
  "message": "This contract has already been uploaded",
  "existing_contract_id": "660e8400-e29b-41d4-a716-446655440000"
}
```

---

#### GET /api/v1/contracts
List all contracts for the authenticated user.

**Query Parameters:**
- `status` (optional): Filter by status (pending, processing, completed, failed)
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 10, max: 100)

**Response:** `200 OK`
```json
{
  "contracts": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440000",
      "file_name": "contract_of_sale.pdf",
      "status": "completed",
      "created_at": "2026-03-07T00:00:00Z",
      "report": {
        "id": "770e8400-e29b-41d4-a716-446655440000",
        "risk_score": 75
      }
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 10,
    "total": 1,
    "total_pages": 1
  }
}
```

---

#### GET /api/v1/contracts/{contract_id}
Get details of a specific contract.

**Response:** `200 OK`
```json
{
  "id": "660e8400-e29b-41d4-a716-446655440000",
  "file_name": "contract_of_sale.pdf",
  "file_size": 1024000,
  "file_url": "https://s3.amazonaws.com/...",
  "status": "completed",
  "is_duplicate": false,
  "metadata": {
    "property_address": "123 Smith St, Sydney NSW 2000",
    "vendor": "Jane Doe",
    "purchaser": "John Smith",
    "price": 1200000
  },
  "created_at": "2026-03-07T00:00:00Z",
  "updated_at": "2026-03-07T00:05:00Z"
}
```

---

### Reports

#### GET /api/v1/reports/{report_id}
Get the analysis report for a contract.

**Response:** `200 OK`
```json
{
  "id": "770e8400-e29b-41d4-a716-446655440000",
  "contract_id": "660e8400-e29b-41d4-a716-446655440000",
  "risk_score": 75,
  "risk_level": "moderate",
  "summary": "This contract appears to be standard with a few areas requiring attention...",
  "risks": [
    {
      "category": "settlement",
      "severity": "medium",
      "title": "Extended Settlement Period",
      "description": "Settlement period of 90 days is longer than typical",
      "recommendation": "Consider negotiating a shorter settlement period"
    },
    {
      "category": "special_conditions",
      "severity": "high",
      "title": "Subject to Sale Clause",
      "description": "Contract is subject to sale of purchaser's property",
      "recommendation": "Ensure your current property is market-ready before proceeding"
    }
  ],
  "clauses": {
    "property": "123 Smith St, Sydney NSW 2000",
    "price": 1200000,
    "deposit": 60000,
    "settlement_date": "2026-06-07",
    "special_conditions": [
      "Subject to finance approval",
      "Subject to building and pest inspection"
    ]
  },
  "created_at": "2026-03-07T00:05:00Z"
}
```

---

#### POST /api/v1/reports/{report_id}/share
Generate a shareable link for the report.

**Request Body:**
```json
{
  "expiry_days": 7,
  "password": "optional_password"
}
```

**Response:** `200 OK`
```json
{
  "share_url": "https://contractcheck.ai/share/abc123",
  "share_token": "abc123",
  "expires_at": "2026-03-14T00:00:00Z"
}
```

---

#### GET /api/v1/reports/shared/{share_token}
Access a shared report (no authentication required).

**Query Parameters:**
- `password` (optional): Password if report is protected

**Response:** `200 OK`
```json
{
  "report": {
    "risk_score": 75,
    "summary": "...",
    "risks": [...]
  }
}
```

---

### Payments

#### POST /api/v1/payments/create-intent
Create a Stripe payment intent.

**Request Body:**
```json
{
  "contract_id": "660e8400-e29b-41d4-a716-446655440000",
  "price_type": "single"  // Options: single, bundle, unlimited
}
```

**Response:** `200 OK`
```json
{
  "client_secret": "pi_xxx_secret_xxx",
  "payment_intent_id": "pi_xxx",
  "amount": 4900,
  "currency": "aud"
}
```

---

#### POST /api/v1/payments/webhook
Stripe webhook endpoint (handled by backend).

**Headers:**
```http
Stripe-Signature: <webhook_signature>
```

---

### User Profile

#### GET /api/v1/users/me
Get current user profile.

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Smith",
  "created_at": "2026-03-07T00:00:00Z",
  "contracts_count": 5,
  "subscription": {
    "type": "single",
    "contracts_remaining": 2
  }
}
```

---

#### PATCH /api/v1/users/me
Update user profile.

**Request Body:**
```json
{
  "full_name": "John Smith Jr."
}
```

**Response:** `200 OK`
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "email": "user@example.com",
  "full_name": "John Smith Jr.",
  "updated_at": "2026-03-07T01:00:00Z"
}
```

---

## ⚠️ Error Responses

### Common Error Codes

- `400 Bad Request` - Invalid request parameters
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `409 Conflict` - Duplicate resource
- `422 Unprocessable Entity` - Validation error
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

### Error Format

```json
{
  "error": "error_code",
  "message": "Human-readable error message",
  "details": {
    "field": "email",
    "reason": "Invalid email format"
  }
}
```

---

## 🚦 Rate Limiting

- **Standard endpoints:** 100 requests per minute
- **Upload endpoints:** 10 requests per minute
- **Auth endpoints:** 20 requests per minute

**Headers:**
```http
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1646155200
```

---

## 📊 Pagination

List endpoints support cursor-based pagination.

**Query Parameters:**
- `page`: Page number (default: 1)
- `limit`: Items per page (default: 10, max: 100)

**Response Headers:**
```http
X-Pagination-Total: 50
X-Pagination-Pages: 5
X-Pagination-Page: 1
```

---

## 🔍 Filtering & Sorting

**Query Parameters:**
- `status`: Filter by status
- `sort`: Sort field (e.g., `created_at`)
- `order`: Sort order (`asc` or `desc`)

**Example:**
```
GET /api/v1/contracts?status=completed&sort=created_at&order=desc
```

---

## 📝 Webhooks

### Contract Analysis Complete

**POST to your webhook URL:**
```json
{
  "event": "contract.analysis_complete",
  "timestamp": "2026-03-07T00:05:00Z",
  "data": {
    "contract_id": "660e8400-e29b-41d4-a716-446655440000",
    "report_id": "770e8400-e29b-41d4-a716-446655440000",
    "risk_score": 75
  }
}
```

---

## 🧪 Testing

### Sandbox Environment

Use these credentials for testing:
- **Email:** test@contractcheck.ai
- **Password:** TestPass123!
- **Stripe Card:** 4242 4242 4242 4242

---

## 📖 OpenAPI Specification

Full OpenAPI spec available at:
- Production: `https://api.contractcheck.ai/openapi.json`
- Development: `http://localhost:8000/openapi.json`

Interactive docs:
- Swagger UI: `/docs`
- ReDoc: `/redoc`

---

**API Version: 1.0.0**
