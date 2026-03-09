# ContractCheck AI 🏠

> AI-powered property contract analysis for Australian home buyers

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.3-blue)](https://www.typescriptlang.org/)
[![Python](https://img.shields.io/badge/Python-3.11-blue)](https://www.python.org/)
[![Next.js](https://img.shields.io/badge/Next.js-14-black)](https://nextjs.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green)](https://fastapi.tiangolo.com/)

---

## 📋 Overview

**ContractCheck AI** is a production-quality web application that helps Australian property buyers understand their Contracts of Sale using AI analysis.

### 🎯 Key Features

- ✅ **PDF Upload** - Drag & drop contract uploads
- ✅ **AI Analysis** - Claude 3.5 Sonnet + GPT-4.1 powered analysis
- ✅ **Risk Detection** - Identify unusual clauses and risks
- ✅ **1-Page Summary** - Plain English buyer-friendly report
- ✅ **Shareable Reports** - Share with family/solicitors
- ✅ **Duplicate Detection** - Avoid re-analyzing same contracts
- ✅ **Notifications** - Email alerts when analysis complete
- ✅ **Secure Payments** - Stripe integration

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Next.js)                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Upload  │  │ Dashboard│  │  Report  │  │  Payment │       │
│  │   Page   │  │   Page   │  │   Page   │  │   Page   │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                          │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │  Auth    │  │ Contract │  │  AI      │  │ Payment  │       │
│  │  API     │  │   API    │  │  Service │  │   API    │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Redis     │  │   AWS S3     │
│  (Supabase)  │  │   (Celery)   │  │  (Storage)   │
└──────────────┘  └──────────────┘  └──────────────┘
        │                   │
        ▼                   ▼
┌──────────────┐  ┌──────────────┐
│   Vector     │  │    Email     │
│   Search     │  │   (Resend)   │
└──────────────┘  └──────────────┘
```

---

## 🔄 Data Pipeline

```
PDF Upload
    ↓
Document Parsing (LlamaParse)
    ↓
Contract Structure Extraction (GPT-4.1)
    ↓
Clause Chunking (LangChain)
    ↓
Vector Embedding (OpenAI Embeddings)
    ↓
AI Risk Analysis (Claude 3.5 Sonnet)
    ↓
Risk Score Generation
    ↓
Plain English Summary (GPT-4.1)
    ↓
Shareable Report Generation
    ↓
Email Notification
```

---

## 🛠️ Tech Stack

### Frontend
- **Framework:** Next.js 14 (App Router)
- **Styling:** TailwindCSS
- **UI Components:** shadcn/ui
- **Animations:** Framer Motion
- **Forms:** React Hook Form + Zod
- **State:** Zustand
- **HTTP Client:** Axios

### Backend
- **Framework:** FastAPI (Python 3.11+)
- **Database:** PostgreSQL (via Supabase)
- **Vector Search:** Supabase Vector (pgvector)
- **File Storage:** AWS S3
- **Job Queue:** Redis + Celery
- **Document Parsing:** LlamaParse
- **AI Models:** Claude 3.5 Sonnet, GPT-4.1
- **Embeddings:** OpenAI Text-Embedding-3-Small

### Infrastructure
- **Authentication:** Supabase Auth
- **Payments:** Stripe
- **Email:** Resend
- **Logging:** Structlog
- **Monitoring:** Sentry
- **Deployment:** Vercel (frontend) + Railway (backend)

---

## 📁 Project Structure

```
contractcheck-ai/
├── frontend/                    # Next.js frontend
│   ├── src/
│   │   ├── app/                # App router pages
│   │   │   ├── (auth)/         # Auth pages
│   │   │   ├── (dashboard)/    # Protected pages
│   │   │   ├── api/            # API routes
│   │   │   ├── layout.tsx      # Root layout
│   │   │   └── page.tsx        # Home page
│   │   ├── components/         # React components
│   │   │   ├── ui/             # shadcn/ui components
│   │   │   ├── upload/         # Upload components
│   │   │   ├── report/         # Report components
│   │   │   └── shared/         # Shared components
│   │   ├── lib/                # Utilities
│   │   │   ├── api.ts          # API client
│   │   │   ├── supabase.ts     # Supabase client
│   │   │   ├── stripe.ts       # Stripe client
│   │   │   └── utils.ts        # Helpers
│   │   ├── hooks/              # Custom hooks
│   │   ├── types/              # TypeScript types
│   │   └── styles/             # Global styles
│   ├── public/                 # Static assets
│   ├── tests/                  # Frontend tests
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── next.config.js
│
├── backend/                     # FastAPI backend
│   ├── app/
│   │   ├── api/                # API routes
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── contracts.py
│   │   │   │   ├── payments.py
│   │   │   │   └── reports.py
│   │   │   └── deps.py         # Dependencies
│   │   ├── core/               # Core config
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── logging.py
│   │   ├── models/             # SQLAlchemy models
│   │   │   ├── user.py
│   │   │   ├── contract.py
│   │   │   ├── report.py
│   │   │   └── payment.py
│   │   ├── schemas/            # Pydantic schemas
│   │   │   ├── contract.py
│   │   │   ├── report.py
│   │   │   └── payment.py
│   │   ├── services/           # Business logic
│   │   │   ├── ai/
│   │   │   │   ├── claude.py
│   │   │   │   ├── openai.py
│   │   │   │   └── embeddings.py
│   │   │   ├── parser/
│   │   │   │   └── llamaparse.py
│   │   │   ├── s3.py
│   │   │   ├── stripe.py
│   │   │   └── email.py
│   │   ├── tasks/              # Celery tasks
│   │   │   ├── contract_analysis.py
│   │   │   ├── report_generation.py
│   │   │   └── email_notifications.py
│   │   ├── utils/              # Utilities
│   │   │   ├── retry.py
│   │   │   ├── hashing.py
│   │   │   └── validators.py
│   │   └── main.py             # FastAPI app
│   ├── tests/                  # Backend tests
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── Dockerfile
│
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md
│   ├── API.md
│   ├── DATABASE.md
│   └── DEPLOYMENT.md
│
├── scripts/                     # Utility scripts
│   ├── setup.sh
│   ├── seed_db.py
│   └── deploy.sh
│
├── infrastructure/              # IaC (Terraform/CDK)
│   ├── main.tf
│   └── variables.tf
│
├── .gitignore
├── .env.example
├── docker-compose.yml
└── README.md
```

---

## 🗄️ Database Schema

### Users (Supabase Auth)
```sql
-- Handled by Supabase
auth.users
```

### Contracts
```sql
CREATE TABLE contracts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    file_hash VARCHAR(64) UNIQUE NOT NULL,
    file_url TEXT NOT NULL,
    file_name VARCHAR(255),
    file_size INTEGER,
    status VARCHAR(50) DEFAULT 'pending',
    parsed_text TEXT,
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Contract Embeddings (Vector)
```sql
-- Enable pgvector
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE contract_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    contract_id UUID REFERENCES contracts(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding vector(1536),
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX ON contract_embeddings USING ivfflat (embedding vector_cosine_ops);
```

### Reports
```sql
CREATE TABLE reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    contract_id UUID REFERENCES contracts(id) ON DELETE CASCADE,
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    risk_score INTEGER CHECK (risk_score >= 0 AND risk_score <= 100),
    summary TEXT NOT NULL,
    risks JSONB NOT NULL,
    clauses JSONB NOT NULL,
    share_token VARCHAR(64) UNIQUE,
    is_shared BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

### Payments
```sql
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    contract_id UUID REFERENCES contracts(id) ON DELETE SET NULL,
    stripe_payment_intent_id VARCHAR(255) UNIQUE,
    amount_cents INTEGER NOT NULL,
    currency VARCHAR(3) DEFAULT 'AUD',
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```

---

## 🔐 Environment Variables

### Frontend (.env.local)
```bash
NEXT_PUBLIC_SUPABASE_URL=your_supabase_url
NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_STRIPE_PUBLISHABLE_KEY=pk_test_xxx
```

### Backend (.env)
```bash
# Supabase
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_service_role_key

# OpenAI
OPENAI_API_KEY=sk-xxx

# Anthropic
ANTHROPIC_API_KEY=sk-ant-xxx

# LlamaParse
LLAMAPARSE_API_KEY=llx-xxx

# AWS
AWS_ACCESS_KEY_ID=xxx
AWS_SECRET_ACCESS_KEY=xxx
AWS_S3_BUCKET=contractcheck-ai
AWS_REGION=ap-southeast-2

# Redis
REDIS_URL=redis://localhost:6379/0

# Stripe
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_WEBHOOK_SECRET=whsec_xxx

# Resend
RESEND_API_KEY=re_xxx

# App
APP_ENV=development
APP_SECRET_KEY=your_secret_key
DATABASE_URL=postgresql://...
```

---

## 🚀 Getting Started

### Prerequisites
- Node.js 20+
- Python 3.11+
- Docker & Docker Compose
- Supabase account
- AWS account
- Stripe account
- Resend account

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/contractcheck-ai.git
cd contractcheck-ai

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials

# Frontend setup
cd ../frontend
npm install
cp .env.example .env.local
# Edit .env.local with your credentials

# Start services
docker-compose up -d

# Run migrations
cd ../backend
alembic upgrade head

# Start backend
uvicorn app.main:app --reload

# Start frontend (new terminal)
cd ../frontend
npm run dev
```

### Development

```bash
# Run backend tests
cd backend
pytest

# Run frontend tests
cd frontend
npm run test

# Run e2e tests
npm run test:e2e
```

---

## 📊 AI Analysis Pipeline

### Step 1: Document Parsing
```python
# LlamaParse extracts text from PDF
result = llamaparse.parse(pdf_file)
text = result.text
```

### Step 2: Structure Extraction
```python
# GPT-4.1 identifies sections
sections = openai_service.extract_sections(text)
# Returns: {vendor, purchaser, property, price, deposit, settlement, special_conditions}
```

### Step 3: Clause Chunking
```python
# Split into analyzable chunks
chunks = langchain.text_splitter.split_text(
    text,
    chunk_size=1000,
    chunk_overlap=200
)
```

### Step 4: Vector Embedding
```python
# Create embeddings for each chunk
embeddings = openai_service.create_embeddings(chunks)
# Store in Supabase Vector
```

### Step 5: Risk Analysis
```python
# Claude 3.5 Sonnet analyzes for risks
risks = claude_service.analyze_risks(
    chunks,
    embedding_search=lambda q: supabase.vector_search(q, top_k=5)
)
```

### Step 6: Summary Generation
```python
# GPT-4.1 creates plain English summary
summary = openai_service.generate_summary(risks, sections)
```

---

## 🎨 Design System

### Colors
```css
/* Primary */
--primary-50: #f0f9ff;
--primary-500: #3b82f6;
--primary-900: #1e3a8a;

/* Success */
--success-500: #22c55e;

/* Warning */
--warning-500: #f59e0b;

/* Danger */
--danger-500: #ef4444;
```

### Typography
```css
/* Headers */
font-family: 'Inter', sans-serif;
font-weight: 600;

/* Body */
font-family: 'Inter', sans-serif;
font-weight: 400;

/* Sizes */
--text-xs: 0.75rem;
--text-sm: 0.875rem;
--text-base: 1rem;
--text-lg: 1.125rem;
--text-xl: 1.25rem;
--text-2xl: 1.5rem;
--text-3xl: 1.875rem;
--text-4xl: 2.25rem;
```

### Spacing
```css
--space-1: 0.25rem;
--space-2: 0.5rem;
--space-3: 0.75rem;
--space-4: 1rem;
--space-6: 1.5rem;
--space-8: 2rem;
--space-12: 3rem;
--space-16: 4rem;
```

---

## 🧪 Testing Strategy

### Unit Tests
- Frontend: Jest + React Testing Library
- Backend: Pytest
- AI Services: Mocked responses

### Integration Tests
- API endpoints
- Database operations
- External services (mocked)

### E2E Tests
- Playwright
- Critical user flows

---

## 🚢 Deployment

### Frontend (Vercel)
```bash
vercel --prod
```

### Backend (Railway)
```bash
railway login
railway init
railway up
```

### Database Migrations
```bash
alembic upgrade head
```

---

## 📈 Monitoring

- **Error Tracking:** Sentry
- **Logging:** Structlog → CloudWatch
- **Metrics:** Prometheus + Grafana
- **Uptime:** Better Uptime

---

## 🔒 Security

- ✅ HTTPS only
- ✅ JWT authentication
- ✅ Rate limiting
- ✅ Input validation
- ✅ SQL injection prevention (parameterized queries)
- ✅ XSS protection
- ✅ CORS configuration
- ✅ File upload validation (type, size)
- ✅ Environment variable encryption

---

## 💰 Pricing

- **Single Contract:** $49 AUD
- **3 Contracts:** $129 AUD ($43 each)
- **Unlimited (Monthly):** $199 AUD/month

---

## 📚 Documentation

- [Architecture Guide](./docs/ARCHITECTURE.md)
- [API Documentation](./docs/API.md)
- [Database Schema](./docs/DATABASE.md)
- [Deployment Guide](./docs/DEPLOYMENT.md)

---

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) for details.

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

- **Frank Tran** - *Initial work* - [anhcuongg](https://github.com/anhcuongg)

---

## 🙏 Acknowledgments

- OpenAI for GPT-4.1
- Anthropic for Claude 3.5 Sonnet
- Supabase for backend infrastructure
- Vercel for frontend hosting
- All open-source contributors

---

**Built with ❤️ for Australian home buyers**
