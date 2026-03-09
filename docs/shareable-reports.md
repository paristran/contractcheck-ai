# Shareable Property Reports

This document describes the shareable property reports feature.

## Public URLs

Each analyzed contract generates a public URL:

### Format 1: By Contract ID
```
/report/{contract-id}
```

Example: `https://contractcheck.ai/report/abc123`

### Format 2: By Share Token
```
/report/shared/{share-token}
```

Example: `https://contractcheck.ai/report/shared/xyz789`

## Public Report Page

### Displayed Content

1. **Property address** - Full address of the property
2. **Risk score** - 0-100 (lower is better)
3. **Key risks** - List of identified risks with:
   - Severity (low/medium/high)
   - Category
   - Title
   - Description
   - Recommendation
4. **Financial terms** - Extracted from contract:
   - Purchase price
   - Deposit amount & percentage
   - Settlement period
5. **AI summary** - Plain English summary of the contract
6. **Upload another contract button** - CTA for users

## SEO Optimization

### Meta Tags
- **Title:** `{property_address} - Contract Analysis Report | ContractCheck AI`
- **Description:** AI summary excerpt
- **Keywords:** property contract, contract analysis, [address], risk assessment, conveyancing, Australia
- **Open Graph:** Image with property address and risk score

- **Twitter Card:** Summary with risk score

### Structured Data (JSON-LD)
```json
{
  "@context": "https://schema.org",
  "@type": "Report",
  "name": "Property Contract Analysis - 42 Harbour View Drive",
  "description": "This contract appears...",
  "datePublished": "2026-03-08",
  "author": {
    "@type": "Organization",
    "name": "ContractCheck AI",
    "url": "https://contractcheck.ai"
  },
  "about": {
    "@type": "RealEstateListing",
    "address": {
      "@type": "PostalAddress",
      "streetAddress": "42 Harbour View Drive",
      "addressCountry": "AU"
    }
  }
}
```

### SEO Benefits
- **Searchable by address** - Users searching for property addresses can discover reports
- **Social sharing** - Rich previews when shared on social media
- **Local SEO** - Targets Australian property buyers
- **Schema markup** - Google can understand the display rich results

## Implementation

### Backend

**File:** `backend/app/api/v1/public.py`

**Endpoints:**
- `GET /api/v1/public/report/{contract_id}` - Get public report by ID
- `GET /api/v1/public/report/by-address/{address}` - Search reports by address

### Frontend

**Files:**
- `frontend/src/app/report/[id]/page.tsx` - Server component with SEO
- `frontend/src/app/report/[id]/client.tsx` - Client component with UI
- `frontend/src/app/report/shared/[token]/page.tsx` - Server component for shared
- `frontend/src/app/report/shared/[token]/client.tsx` - Client component for shared

### Features
- Server-side rendering for SEO
- Dynamic metadata generation
- JSON-LD structured data
- Responsive design
- Premium UI with Apple/Tesla aesthetics
- Animated components with Framer Motion

## Usage

### Share a Report

From the dashboard or users can share their reports:

1. Click the "Share" button
2. Report becomes publicly accessible at `/report/{contract-id}`
3. Share link can be copied and shared with family/advisors

### Access Shared Report

1. Open shared URL
2. View full analysis (no login required)
3. Click "Upload another contract" to analyse their own

## Configuration

Add to `.env`:
```
FRONTEND_URL=https://contractcheck.ai
NEXT_PUBLIC_API_URL=http://localhost:8000
```
