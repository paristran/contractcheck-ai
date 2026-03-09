"""
AI Services for contract analysis
"""
import json
from typing import List, Optional, Dict, Any
from tenacity import retry, stop_after_attempt, wait_exponential
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class OpenAIService:
    """Service for OpenAI API interactions"""
    
    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4-turbo-preview"
        self.embedding_model = "text-embedding-3-small"
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def extract_contract_structure(self, text: str) -> Dict[str, Any]:
        """
        Extract structured data from contract text using GPT-4
        """
        prompt = f"""Analyze the following Australian property contract and extract key information.

Contract Text:
{text[:15000]}

Extract and return JSON with the following structure:
{{
    "property_address": "Full property address",
    "vendor_name": "Name of seller/vendor",
    "purchaser_name": "Name of buyer/purchaser",
    "purchase_price": float,
    "deposit_amount": float,
    "deposit_percentage": float,
    "settlement_period_days": int,
    "settlement_date": "YYYY-MM-DD",
    "special_conditions_count": int,
    "special_conditions_summary": ["list of special condition summaries"]
}}

Return ONLY valid JSON, no additional text."""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a legal document analyzer. Extract structured data from property contracts accurately. Always return valid JSON."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.1,
                response_format={"type": "json_object"},
            )
            
            result = json.loads(response.choices[0].message.content)
            logger.info("contract_structure_extracted", keys=list(result.keys()))
            return result
            
        except Exception as e:
            logger.error("contract_structure_extraction_failed", error=str(e))
            raise
    
    async def generate_summary(self, risks: List[Dict], context: Dict) -> str:
        """
        Generate a plain English summary of the contract analysis
        """
        risks_text = json.dumps(risks, indent=2) if risks else "No significant risks identified"
        purchase_price = context.get('purchase_price', 0) or 0
        
        prompt = f"""Based on the following analysis of a property contract, write a clear, plain English summary for the buyer.

Property: {context.get('property_address', 'Unknown')}
Purchase Price: ${purchase_price:,.0f}

Identified Risks:
{risks_text}

Write a 3-5 sentence summary that:
1. Overall assessment of the contract
2. Key areas requiring attention
3. Recommendations for the buyer

Be conversational and helpful, not legalistic."""

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant explaining property contracts to home buyers. Use plain English, avoid jargon."},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=500,
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error("summary_generation_failed", error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Create embeddings for text chunks
        """
        try:
            response = await self.client.embeddings.create(
                model=self.embedding_model,
                input=texts,
            )
            
            embeddings = [item.embedding for item in response.data]
            logger.info("embeddings_created", count=len(embeddings))
            return embeddings
            
        except Exception as e:
            logger.error("embedding_creation_failed", error=str(e))
            raise


class ClaudeService:
    """Service for Anthropic Claude API interactions"""
    
    def __init__(self):
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)
        self.model = "claude-3-5-sonnet-20241022"
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def analyze_risks(
        self,
        contract_text: str,
        extracted_data: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """
        Analyze contract for potential risks and unusual clauses
        """
        prompt = f"""You are an expert conveyancer reviewing an Australian property contract. 

Analyze the following contract and identify potential risks, unusual clauses, or issues the buyer should be aware of.

Extracted Data:
{json.dumps(extracted_data, indent=2)}

Contract Text (excerpt):
{contract_text[:12000]}

For each risk identified, provide:
1. severity: "low", "medium", or "high"
2. category: e.g., "Settlement Terms", "Special Conditions", "Finance", "Building & Pest", etc.
3. title: Brief descriptive title (5-8 words)
4. description: What the issue is (2-3 sentences)
5. recommendation: What the buyer should do (1-2 sentences)

Return JSON array of risks, ordered by severity (high first).
Return ONLY valid JSON, no additional text.

Example format:
[
  {{
    "severity": "high",
    "category": "Settlement Terms",
    "title": "Short Settlement Period",
    "description": "The settlement period is only 30 days, which is shorter than typical.",
    "recommendation": "Confirm with your lender that finance can be approved within this timeframe."
  }}
]"""

        try:
            response = await self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                messages=[
                    {"role": "user", "content": prompt},
                ],
            )
            
            content = response.content[0].text
            # Extract JSON from response
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            risks = json.loads(content.strip())
            logger.info("risks_analyzed", count=len(risks))
            return risks
            
        except Exception as e:
            logger.error("risk_analysis_failed", error=str(e))
            raise
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def calculate_risk_score(self, risks: List[Dict]) -> int:
        """
        Calculate overall risk score based on identified risks
        Score: 0-100 (lower is better/safer)
        """
        if not risks:
            return 10  # Very low risk
        
        severity_weights = {"high": 25, "medium": 12, "low": 5}
        
        total_risk = sum(
            severity_weights.get(r.get("severity", "low"), 5)
            for r in risks
        )
        
        # Cap at 100
        score = min(100, 10 + total_risk)
        
        logger.info("risk_score_calculated", score=score, risk_count=len(risks))
        return score


# Singleton instances
openai_service = OpenAIService()
claude_service = ClaudeService()
