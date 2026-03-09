# ContractCheck AI - System Architecture

> Detailed technical architecture for the ContractCheck AI platform

---

## 🎯 Design Principles

1. **Scalability** - Handle thousands of concurrent analyses
2. **Reliability** - 99.9% uptime SLA
3. **Security** - Bank-grade security for sensitive documents
4. **Performance** - Sub-3-second page loads, 30-second analysis
5. **Maintainability** - Clean code, comprehensive tests
6. **Cost Efficiency** - Pay-per-use AI services, serverless where possible

---

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                          USERS                                   │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Desktop  │  │  Tablet  │  │  Mobile  │  │   API    │       │
│  │ Browser  │  │ Browser  │  │ Browser  │  │ Clients  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      CDN (CloudFront)                            │
│  - Static assets                                                 │
│  - Edge caching                                                  │
│  - DDoS protection                                               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FRONTEND (Next.js)                            │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                    App Router                              │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  │  │
│  │  │   Home   │  │(Auth)/   │  │(Dashboard)│  │   API/   │  │  │
│  │  │   Page   │  │  Login   │  │  Upload   │  │  Routes  │  │  │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────┘  │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                  State Management                          │  │
│  │  - Zustand (global state)                                  │  │
│  │  - React Query (server state)                              │  │
│  │  - React Hook Form (form state)                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   UI Components                            │  │
│  │  - shadcn/ui (base components)                             │  │
│  │  - Framer Motion (animations)                              │  │
│  │  - TailwindCSS (styling)                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                    API Gateway (Kong/APISIX)                     │
│  - Rate limiting                                                 │
│  - Authentication                                                │
│  - Request routing                                               │
│  - Load balancing                                                │
└───────────────────────────┬─────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
        ▼                   ▼                   ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Backend    │  │   Backend    │  │   Backend    │
│  (FastAPI)   │  │  (FastAPI)   │  │  (FastAPI)   │
│  Instance 1  │  │  Instance 2  │  │  Instance 3  │
└──────┬───────┘  └──────┬───────┘  └──────┬───────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│  PostgreSQL  │  │    Redis     │  │   AWS S3     │
│  (Supabase)  │  │   Cluster    │  │  (Storage)   │
└──────┬───────┘  └──────┬───────┘  └──────────────┘
       │                 │
       ▼                 ▼
┌──────────────┐  ┌──────────────┐
│   Vector     │  │   Celery     │
│   Search     │  │   Workers    │
│  (pgvector)  │  │   (AI Jobs)  │
└──────────────┘  └──────┬───────┘
                          │
        ┌─────────────────┼─────────────────┐
        │                 │                 │
        ▼                 ▼                 ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   Claude     │  │   OpenAI     │  │  LlamaParse  │
│  3.5 Sonnet  │  │    GPT-4.1   │  │   Service    │
└──────────────┘  └──────────────┘  └──────────────┘
```

---

## 🔄 Request Flow

### 1. Contract Upload Flow

```
User Uploads PDF
    ↓
Frontend validates file (type, size)
    ↓
Generate file hash (SHA-256)
    ↓
Check for duplicates (hash lookup)
    ↓
Upload to S3 (presigned URL)
    ↓
Create Contract record (status: pending)
    ↓
Enqueue analysis job (Celery)
    ↓
Return contract ID to user
    ↓
[Background Processing Begins]
```

### 2. Background Analysis Flow

```
Celery Worker picks up job
    ↓
Download PDF from S3
    ↓
Parse with LlamaParse
    ↓
Extract structure (GPT-4.1)
    ↓
Chunk text (LangChain)
    ↓
Create embeddings (OpenAI)
    ↓
Store embeddings (Supabase Vector)
    ↓
Analyze for risks (Claude 3.5 Sonnet)
    ↓
Calculate risk score
    ↓
Generate plain English summary (GPT-4.1)
    ↓
Create Report record
    ↓
Update Contract status (complete)
    ↓
Send email notification (Resend)
    ↓
[User receives email with link to report]
```

### 3. Payment Flow

```
User clicks "Purchase Analysis"
    ↓
Create Payment Intent (Stripe)
    ↓
Redirect to Stripe Checkout
    ↓
User completes payment
    ↓
Stripe webhook received
    ↓
Update Payment record (status: paid)
    ↓
Unlock contract analysis
    ↓
[Analysis job continues]
```

---

## 🗄️ Database Design

### Entity Relationship Diagram

```
┌─────────────┐
│    User     │
│─────────────│
│ id (PK)     │──┐
│ email       │  │
│ created_at  │  │
└─────────────┘  │
                 │
                 │ 1:N
                 │
┌─────────────┐  │
│  Contract   │  │
│─────────────│  │
│ id (PK)     │◄─┘
│ user_id(FK) │
│ file_hash   │
│ status      │
│ metadata    │
└──────┬──────┘
       │
       │ 1:N
       │
┌──────┴──────┐       ┌──────────────┐
│ Embedding   │       │    Report    │
│─────────────│       │──────────────│
│ id (PK)     │       │ id (PK)      │
│ contract_id │       │ contract_id  │
│ chunk_index │       │ risk_score   │
│ embedding   │       │ summary      │
└─────────────┘       │ risks        │
                      │ share_token  │
                      └──────────────┘
                             │
                             │ 1:1
                             │
                      ┌──────┴──────┐
                      │   Payment   │
                      │─────────────│
                      │ id (PK)     │
                      │ report_id   │
                      │ amount      │
                      │ status      │
                      └─────────────┘
```

### Indexes

```sql
-- Performance indexes
CREATE INDEX idx_contracts_user_id ON contracts(user_id);
CREATE INDEX idx_contracts_status ON contracts(status);
CREATE INDEX idx_contracts_file_hash ON contracts(file_hash);
CREATE INDEX idx_reports_share_token ON reports(share_token);
CREATE INDEX idx_payments_user_id ON payments(user_id);

-- Vector search index
CREATE INDEX idx_embeddings_vector ON contract_embeddings 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

---

## 🔐 Security Architecture

### Authentication Flow

```
User Login Request
    ↓
Supabase Auth validates credentials
    ↓
Returns JWT token
    ↓
Frontend stores token (httpOnly cookie)
    ↓
Subsequent requests include token
    ↓
Backend validates token with Supabase
    ↓
User identity confirmed
```

### Authorization

```python
# Role-based access control (RBAC)
ROLES = {
    "user": ["read:own_contracts", "write:own_contracts"],
    "admin": ["read:all_contracts", "write:all_contracts"]
}

# Middleware checks permissions
@require_permission("read:own_contracts")
async def get_contract(contract_id: str, user: User):
    # Only allow access to user's own contracts
    if contract.user_id != user.id:
        raise ForbiddenError()
    return contract
```

### Data Encryption

- **At Rest:** AES-256 encryption (S3, PostgreSQL)
- **In Transit:** TLS 1.3
- **Sensitive Fields:** Application-level encryption (e.g., file_hash)

---

## 🚀 Performance Optimization

### Frontend

```typescript
// Code splitting
const ReportPage = dynamic(() => import('./ReportPage'), {
  loading: () => <LoadingSpinner />,
  ssr: false
});

// Image optimization
<Image 
  src="/hero.png" 
  alt="Hero"
  width={1200}
  height={600}
  priority
/>

// Static generation
export async function generateStaticParams() {
  return [{ id: '1' }, { id: '2' }];
}
```

### Backend

```python
# Connection pooling
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10
)

# Caching
@cache.cached(timeout=300, key_prefix='contract_{contract_id}')
async def get_contract(contract_id: str):
    return await db.contracts.find(contract_id)

# Async operations
async def analyze_contract(contract_id: str):
    # Non-blocking I/O
    pdf = await s3.download_async(contract_id)
    text = await llamaparse.parse_async(pdf)
    # ...
```

### Database

```sql
-- Materialized views for analytics
CREATE MATERIALIZED VIEW user_analytics AS
SELECT 
    user_id,
    COUNT(*) as contract_count,
    AVG(risk_score) as avg_risk_score
FROM contracts
JOIN reports ON contracts.id = reports.contract_id
GROUP BY user_id;

-- Refresh periodically
REFRESH MATERIALIZED VIEW user_analytics;
```

---

## 📊 Monitoring & Observability

### Metrics

```python
# Custom metrics
from prometheus_client import Counter, Histogram

CONTRACTS_PROCESSED = Counter(
    'contracts_processed_total',
    'Total contracts processed'
)

ANALYSIS_TIME = Histogram(
    'contract_analysis_seconds',
    'Time spent analyzing contracts'
)

@ANALYSIS_TIME.time()
def analyze_contract(contract_id):
    # Analysis logic
    CONTRACTS_PROCESSED.inc()
```

### Logging

```python
# Structured logging
import structlog

logger = structlog.get_logger()

async def upload_contract(user_id: str, file: UploadFile):
    logger.info(
        "contract_upload_started",
        user_id=user_id,
        file_name=file.filename,
        file_size=file.size
    )
    
    try:
        # Upload logic
        logger.info("contract_upload_completed", contract_id=contract.id)
    except Exception as e:
        logger.error("contract_upload_failed", error=str(e))
        raise
```

### Health Checks

```python
@app.get("/health")
async def health_check():
    checks = {
        "database": await check_database(),
        "redis": await check_redis(),
        "s3": await check_s3(),
        "openai": await check_openai(),
        "claude": await check_claude()
    }
    
    status = "healthy" if all(checks.values()) else "unhealthy"
    
    return {
        "status": status,
        "checks": checks,
        "timestamp": datetime.utcnow()
    }
```

---

## 🔄 CI/CD Pipeline

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run backend tests
        run: |
          cd backend
          pip install -r requirements.txt
          pytest
      - name: Run frontend tests
        run: |
          cd frontend
          npm install
          npm run test

  deploy-frontend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Vercel
        run: vercel --prod --token=${{ secrets.VERCEL_TOKEN }}

  deploy-backend:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Railway
        run: railway up --token=${{ secrets.RAILWAY_TOKEN }}
```

---

## 💰 Cost Estimation

### Monthly Costs (1000 users, 5000 analyses)

| Service | Cost (AUD) |
|---------|-----------|
| Supabase (Pro) | $38 |
| Vercel (Pro) | $28 |
| Railway (2GB RAM) | $20 |
| AWS S3 (100GB) | $3 |
| OpenAI API | $300 |
| Anthropic API | $400 |
| LlamaParse | $100 |
| Resend (10k emails) | $30 |
| **Total** | **$919** |

### Revenue Potential (at $49/analysis)

- 5000 analyses/month = **$245,000**
- **Profit margin:** 99.6%

---

## 🚨 Disaster Recovery

### Backup Strategy

```bash
# Daily database backups
pg_dump $DATABASE_URL > backup_$(date +%Y%m%d).sql

# S3 cross-region replication
aws s3 cp s3://contractcheck-au s3://contractcheck-backup --recursive
```

### Failover Plan

1. **Database:** Supabase automatic failover
2. **Backend:** Multiple Railway instances + load balancer
3. **Frontend:** Vercel edge network (automatic)
4. **Storage:** S3 cross-region replication

---

## 📈 Scaling Strategy

### Horizontal Scaling

```yaml
# docker-compose.yml
services:
  backend:
    deploy:
      replicas: 3
      resources:
        limits:
          cpus: '1'
          memory: 1G
  
  celery:
    deploy:
      replicas: 5  # Scale workers based on queue size
```

### Vertical Scaling

- **Phase 1 (0-1000 users):** 1 vCPU, 1GB RAM
- **Phase 2 (1000-10000 users):** 2 vCPU, 2GB RAM
- **Phase 3 (10000+ users):** 4 vCPU, 4GB RAM

---

**Architecture designed for scale, security, and maintainability**
