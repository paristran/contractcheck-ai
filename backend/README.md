# ContractCheck AI Backend

FastAPI backend for the ContractCheck AI platform.

## Tech Stack

- **Framework:** FastAPI
- **Database:** PostgreSQL (via Supabase)
- **Cache/Queue:** Redis + Celery
- **Storage:** AWS S3
- **AI:** OpenAI GPT-4 + Anthropic Claude
- **Payments:** Stripe
- **Email:** Resend

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py       # Authentication endpoints
│   │   │   ├── contracts.py  # Contract upload/management
│   │   │   ├── reports.py    # Report endpoints
│   │   │   └── payments.py   # Stripe integration
│   │   └── deps.py           # Dependencies (auth, db)
│   │
│   ├── core/
│   │   ├── config.py         # Settings & configuration
│   │   ├── security.py       # JWT & password handling
│   │   └── logging.py        # Structured logging
│   │
│   ├── models/
│   │   ├── models.py         # SQLAlchemy models
│   │   └── database.py       # Database session
│   │
│   ├── schemas/
│   │   └── schemas.py        # Pydantic schemas
│   │
│   ├── services/
│   │   ├── s3_service.py     # AWS S3 operations
│   │   ├── ai_service.py     # OpenAI & Claude
│   │   ├── parser_service.py # LlamaParse
│   │   ├── stripe_service.py # Stripe payments
│   │   └── email_service.py  # Resend emails
│   │
│   ├── tasks/
│   │   ├── celery_app.py     # Celery configuration
│   │   └── contract_tasks.py # Background tasks
│   │
│   ├── utils/
│   │   └── retry.py          # Utility functions
│   │
│   └── main.py               # FastAPI application
│
├── tests/
├── requirements.txt
├── Dockerfile
└── .env.example
```

## Setup

### Prerequisites

- Python 3.11+
- PostgreSQL
- Redis

### Installation

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment variables
cp .env.example .env

# Edit .env with your credentials
```

### Database Setup

```bash
# Create database
createdb contractcheck

# Run migrations (if using Alembic)
alembic upgrade head
```

### Running

```bash
# Start Redis (required for Celery)
redis-server

# Start Celery worker
celery -A app.tasks.celery_app worker --loglevel=info

# Start API server
uvicorn app.main:app --reload --port 8000
```

### Docker

```bash
# Build image
docker build -t contractcheck-api .

# Run container
docker run -p 8000:8000 --env-file .env contractcheck-api
```

## API Endpoints

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/logout` | Logout user |
| GET | `/api/v1/auth/me` | Get current user |

### Contracts

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/contracts/upload` | Upload contract PDF |
| GET | `/api/v1/contracts/{id}/status` | Get processing status |
| GET | `/api/v1/contracts` | List user's contracts |
| DELETE | `/api/v1/contracts/{id}` | Delete contract |

### Reports

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/reports/{contract_id}` | Get analysis report |
| GET | `/api/v1/reports/shared/{token}` | Get shared report |
| POST | `/api/v1/reports/{id}/share` | Generate share link |
| DELETE | `/api/v1/reports/{id}/share` | Revoke share |
| GET | `/api/v1/reports` | List user's reports |

### Payments

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/payments/create` | Create payment intent |
| POST | `/api/v1/payments/confirm` | Confirm payment |
| POST | `/api/v1/payments/webhook` | Stripe webhook |

## Background Tasks

### Contract Analysis Pipeline

When a contract is uploaded, the following pipeline runs:

1. **Download** - Fetch PDF from S3
2. **Parse** - Extract text with LlamaParse
3. **Extract** - Get structure with GPT-4
4. **Analyze** - Identify risks with Claude
5. **Score** - Calculate overall risk score
6. **Generate** - Create plain English summary
7. **Notify** - Send email to user

### Starting Workers

```bash
# Start Celery worker
celery -A app.tasks.celery_app worker --loglevel=info

# Start Celery beat (for scheduled tasks)
celery -A app.tasks.celery_app beat --loglevel=info
```

## Environment Variables

See `.env.example` for all required variables.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `OPENAI_API_KEY` - OpenAI API key
- `ANTHROPIC_API_KEY` - Anthropic API key
- `STRIPE_SECRET_KEY` - Stripe secret key

## Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app

# Run specific test
pytest tests/test_contracts.py
```

## API Documentation

When running in development mode:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Deployment

### Railway

```bash
railway login
railway init
railway up
```

### Docker Compose

```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql+asyncpg://...
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis
      - postgres
  
  worker:
    build: .
    command: celery -A app.tasks.celery_app worker --loglevel=info
    environment:
      - DATABASE_URL=postgresql+asyncpg://...
      - REDIS_URL=redis://redis:6379/0
    depends_on:
      - redis
  
  redis:
    image: redis:alpine
    ports:
      - "6379:6379"
```

## License

MIT
