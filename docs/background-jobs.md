# Background Job Processing

This document describes the background job processing system for contract analysis.

## Architecture

```
User uploads contract
        ↓
   Create job (Celery task)
        ↓
   Send to Redis queue
        ↓
   Worker processes contract
        ↓
   Run AI pipeline
        ↓
   Save report to database
        ↓
   Send email notification
```

## Components

### Redis
- Message broker for Celery
- Stores task queue and results
- Configured in `docker-compose.yml`
- URL: `redis://localhost:6379/0`

### Celery
- Distributed task queue
- Worker processes tasks asynchronously
- Three queues:
  - `analysis` - Contract analysis tasks
  - `reports` - PDF report generation
  - `notifications` - Email notifications

## Workflow

### 1. Upload Contract
```python
# API endpoint: POST /api/v1/contracts/upload
# Validates file, uploads to S3, creates Contract record
# Triggers: analyze_contract.delay(contract_id)
```

### 2. Analysis Pipeline
```python
# Task: analyze_contract
# Steps:
# 1. Download PDF from S3
# 2. Parse with LlamaParse
# 3. Extract structure with GPT-4
# 4. Analyze risks with Claude
# 5. Calculate risk score
# 6. Generate summary
# 7. Save report to database
# 8. Queue email notification
```

### 3. Email Notification
```python
# Task: send_notification_email
# Sends email when analysis completes
# Email text: "Your contract analysis is ready."
```

## Retry Logic

### Retry Policy
- **Max retries:** 3
- **Backoff:** Exponential (1s, 5s, 15s)

### Retryable Errors
| Error Type | Examples | Retry? |
|------------|----------|--------|
| `LLMError` | OpenAI/Claude API failures, rate limits | ✅ |
| `ParsingError` | LlamaParse failures | ✅ |
| `NetworkError` | S3 failures, connection issues | ✅ |
| Other errors | Unknown exceptions | ❌ |

### Backoff Schedule
| Retry # | Delay | Cumulative |
|---------|-------|------------|
| 1 | 1 second | 1s |
| 2 | 5 seconds | 6s |
| 3 | 15 seconds | 21s |

## Running the System

### Start Services
```bash
# Start all services (Redis, Postgres, API, Worker)
docker-compose up -d

# Or start individually
docker-compose up -d redis postgres
docker-compose up -d backend celery-worker
```

### Monitor Tasks
```bash
# View Celery logs
docker-compose logs -f celery-worker

# Access Flower dashboard (task monitoring)
open http://localhost:5555
```

### Run Worker Locally
```bash
# Start Celery worker
celery -A app.tasks.celery_app worker --loglevel=info --concurrency=2

# Start with specific queue
celery -A app.tasks.celery_app worker --loglevel=info -Q analysis
```

## Task Configuration

### celery_app.py
```python
# Task settings
task_track_started=True
task_time_limit=30 * 60  # 30 min max
task_soft_time_limit=25 * 60  # 25 min soft limit
worker_prefetch_multiplier=1  # One task at a time
task_acks_late=True  # Acknowledge after completion

# Rate limits
"analyze_contract": {"rate_limit": "10/m"}
"send_notification_email": {"rate_limit": "30/m"}
```

## Error Handling

### Classification
Errors are automatically classified by type:
- `llm` - API errors from OpenAI/Claude
- `parsing` - Document parsing errors
- `network` - Connection/timeout errors
- `unknown` - Other errors

### Logging
All retry attempts are logged:
```python
logger.warning(
    "task_retry_attempt",
    task_name="analyze_contract",
    contract_id="...",
    retry_count=1,
    max_retries=3,
    delay_seconds=5,
    error_type="llm",
    error_message="Rate limit exceeded",
)
```

## Email Notification

### Template
```
Subject: Your contract analysis is ready.

Body:
Your contract analysis is ready.
[View Report] button
```

### Configuration
Set in `.env`:
```
RESEND_API_KEY=re_xxx
FRONTEND_URL=https://contractcheck.ai
```

## Monitoring

### Health Checks
```bash
# Check Redis
redis-cli ping

# Check Celery worker
celery -A app.tasks.celery_app inspect active

# Check queue length
celery -A app.tasks.celery_app inspect stats
```

### Flower Dashboard
Access at `http://localhost:5555`
- View active tasks
- Monitor worker status
- See task history
- Retry failed tasks

## Best Practices

1. **Always use `delay()`** - Never call tasks directly
2. **Handle errors gracefully** - Use fallbacks for non-critical failures
3. **Log everything** - Structured logging for debugging
4. **Monitor queue length** - Scale workers if needed
5. **Set appropriate timeouts** - Prevent stuck tasks
