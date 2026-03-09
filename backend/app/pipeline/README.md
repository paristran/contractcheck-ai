# ContractCheck AI - Document Processing Pipeline

A 7-step AI pipeline for analyzing Australian property contracts.

## Pipeline Steps

```
┌─────────────────────────────────────────────────────────────┐
│                    CONTRACT PDF INPUT                        │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 1: Document Parser (LlamaParse)                       │
│  • Extract text from PDF                                     │
│  • Preserve document structure                               │
│  • Extract tables and forms                                  │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 2: Contract Chunker                                    │
│  • Split into logical sections                               │
│  • Identify: Property, Title, Special Conditions, etc.      │
│  • Create searchable chunks                                  │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 3: Field Extractor (GPT-4)                            │
│  • Extract structured data:                                  │
│    - Property address                                        │
│    - Purchase price                                          │
│    - Settlement terms                                        │
│    - Easements, covenants                                    │
│    - Special conditions                                      │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 4: Vector Store (Supabase Vector)                     │
│  • Create embeddings for all chunks                         │
│  • Store in vector database                                  │
│  • Enable semantic search                                    │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 5: Risk Detector (Claude 3.5 Sonnet)                  │
│  • Identify potential risks:                                 │
│    - Easements                                               │
│    - Unusual settlement terms                                │
│    - Buyer obligations                                       │
│    - Heritage restrictions                                   │
│    - Flood/Bushfire zones                                    │
│    - Strata issues                                           │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 6: Plain English Explainer                            │
│  • Convert legal jargon to simple language                  │
│  • Example:                                                  │
│    "Drainage easement" → "Sydney Water can access for       │
│                           maintenance"                       │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│  STEP 7: Risk Scorer                                         │
│  • Calculate overall risk score (0-100)                     │
│  • Factor weights by severity and category                  │
│  • Apply bonuses for positive factors                       │
└─────────────────────────┬───────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                     FINAL REPORT                             │
│  • Structured fields                                         │
│  • Detected risks with explanations                         │
│  • Risk score and breakdown                                  │
│  • Plain English summary                                     │
└─────────────────────────────────────────────────────────────┘
```

## Usage

```python
from app.pipeline import ContractPipeline

# Initialize pipeline
pipeline = ContractPipeline()

# Process contract
result = await pipeline.process(
    pdf_content=pdf_bytes,
    contract_id="contract_123",
)

# Access results
print(f"Risk Score: {result.risk_score.final_score}/100")
print(f"Risks Found: {len(result.detected_risks)}")
print(f"Property: {result.extracted_fields.property_address}")
```

## Components

### 1. DocumentParser
Parses PDF documents using LlamaParse for high-accuracy text extraction.

```python
from app.pipeline import DocumentParser

parser = DocumentParser()
parsed = await parser.parse(pdf_bytes)
print(parsed.text)  # Full text
print(parsed.pages)  # Page-by-page content
```

### 2. ContractChunker
Splits documents into logical sections.

```python
from app.pipeline import ContractChunker

chunker = ContractChunker()
chunks = chunker.chunk(text)
# chunks are categorized by SectionType
```

### 3. FieldExtractor
Extracts structured data using GPT-4.

```python
from app.pipeline import FieldExtractor

extractor = FieldExtractor()
fields = await extractor.extract(text)

print(fields.property_address)
print(fields.purchase_price)
print(fields.easements)
```

### 4. VectorStore
Stores embeddings for semantic search.

```python
from app.pipeline import VectorStore

vector_store = VectorStore()
await vector_store.store_chunks(contract_id, chunks)

# Search
results = await vector_store.search("easement restrictions")
```

### 5. RiskDetector
Identifies potential risks using Claude 3.5 Sonnet.

```python
from app.pipeline import RiskDetector

detector = RiskDetector()
risks = await detector.detect_risks(text, fields)

for risk in risks:
    print(f"[{risk.severity}] {risk.title}")
```

### 6. PlainEnglishExplainer
Converts legal language to plain English.

```python
from app.pipeline import PlainEnglishExplainer

explainer = PlainEnglishExplainer()
explanation = await explainer.explain(clause_text)
print(explanation.explanation)
```

### 7. RiskScorer
Calculates overall risk score.

```python
from app.pipeline import RiskScorer

scorer = RiskScorer()
score = scorer.calculate(risks, fields)

print(f"Score: {score.final_score}/100")
print(f"Level: {score.risk_level}")
```

## Risk Score Interpretation

| Score | Level | Interpretation |
|-------|-------|----------------|
| 0-30 | Low | Standard contract, no major issues |
| 31-60 | Medium | Some issues requiring attention |
| 61-100 | High | Significant risks, careful review needed |

## Extracted Fields Schema

```json
{
  "property_address": "123 Smith Street, Sydney NSW 2000",
  "lot_number": "12",
  "plan_number": "DP123456",
  "title_type": "Torrens",
  "purchase_price": 1250000,
  "deposit_amount": 125000,
  "deposit_percentage": 10,
  "settlement_period": 60,
  "settlement_date": "2026-05-01",
  "vendor_name": "John Smith",
  "purchaser_name": "Jane Doe",
  "zoning": "R2 Low Density Residential",
  "easements": [
    {
      "type": "drainage",
      "description": "Sydney Water drainage easement",
      "beneficiary": "Sydney Water"
    }
  ],
  "bushfire_risk": false,
  "flood_risk": false,
  "heritage_restriction": false,
  "strata_scheme": false,
  "special_conditions": [
    {
      "number": "1",
      "title": "Pool Compliance",
      "summary": "Pool must meet current standards",
      "risk_level": "medium"
    }
  ]
}
```

## Environment Variables

Required API keys:
- `LLAMAPARSE_API_KEY` - For PDF parsing
- `OPENAI_API_KEY` - For GPT-4 and embeddings
- `ANTHROPIC_API_KEY` - For Claude 3.5 Sonnet
- `DATABASE_URL` - PostgreSQL with pgvector

## Performance

Typical processing times:
- Step 1 (Parse): 2-5 seconds
- Step 2 (Chunk): < 1 second
- Step 3 (Extract): 5-10 seconds
- Step 4 (Vector): 2-3 seconds
- Step 5 (Risks): 15-30 seconds
- Step 6 (Explain): 5-10 seconds
- Step 7 (Score): < 1 second

**Total: 30-60 seconds per contract**
