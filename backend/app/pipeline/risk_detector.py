"""
Step 5: Risk Detector

Identifies potential risks and issues in contracts.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import json
import asyncio
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class RiskCategory(str, Enum):
    """Categories of contract risks"""
    EASEMENT = "easement"
    SETTLEMENT = "settlement"
    BUYER_OBLIGATION = "buyer_obligation"
    HERITAGE = "heritage"
    FLOOD = "flood"
    BUSHFIRE = "bushfire"
    STRATA = "strata"
    ZONING = "zoning"
    COVENANT = "covenant"
    CAVEAT = "caveat"
    SPECIAL_CONDITION = "special_condition"
    FINANCIAL = "financial"
    LEGAL = "legal"
    PROPERTY = "property"
    OTHER = "other"


class RiskSeverity(str, Enum):
    """Risk severity levels"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass
class DetectedRisk:
    """A detected risk in the contract"""
    id: str
    category: RiskCategory
    severity: RiskSeverity
    title: str
    description: str
    clause_reference: str
    recommendation: str
    plain_english: str
    confidence: float
    legal_implications: List[str]
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "category": self.category.value,
            "severity": self.severity.value,
            "title": self.title,
            "description": self.description,
            "clause_reference": self.clause_reference,
            "recommendation": self.recommendation,
            "plain_english": self.plain_english,
            "confidence": self.confidence,
            "legal_implications": self.legal_implications,
        }


class RiskDetector:
    """
    Step 5: Detect risks in contract using AI analysis.
    
    Identifies:
    - Easements and their implications
    - Unusual settlement terms
    - Buyer obligations
    - Heritage restrictions
    - Flood zones
    - Strata issues
    - And more...
    """
    
    RISK_PROMPTS = {
        "easement": """Analyze any easements mentioned in the contract.

For each easement identified:
1. Type of easement (drainage, right of way, services, etc.)
2. Location on property
3. Beneficiary (who benefits)
4. Impact on property use
5. Severity (low/medium/high)

Identify if the easement:
- Restricts building or renovations
- Requires access for maintenance
- Affects property value
- Creates ongoing obligations"""

        ,
        "settlement": """Analyze the settlement terms for potential risks.

Check for:
- Unusually short settlement period (< 30 days)
- Long settlement period (> 90 days)
- Unusual deposit requirements
- Settlement conditions that favor vendor
- Sunset clauses
- Time-is-of-the-essence provisions

For each risk, explain implications for buyer."""

        ,
        "buyer_obligations": """Identify all buyer obligations in the contract.

Look for:
- Due diligence requirements
- Inspection deadlines
- Finance approval requirements
- Insurance requirements
- Notice requirements
- Compliance obligations

Flag any unreasonable or unusual obligations."""

        ,
        "heritage": """Check for any heritage restrictions.

Identify:
- Heritage listing (state or local)
- Heritage conservation area
- Restrictions on alterations
- Required approvals
- Potential costs
- Impact on renovations

Note: Even unlisted properties in conservation areas have restrictions."""

        ,
        "environmental": """Assess environmental risks.

Check for mentions of:
- Flood zones/flood risk
- Bushfire prone areas
- Contamination
- Asbestos
- Soil issues
- Drainage problems
- Environmental protection zones

For each, note severity and implications."""

        ,
        "strata": """If strata property, analyze strata-related issues.

Check for:
- Strata levies (amount and frequency)
- Special levies pending
- Sinking fund balance
- Building defects history
- Strata management issues
- By-laws restrictions
- Common property disputes
- Pet/rental restrictions"""

        ,
        "special_conditions": """Review all special conditions for risks.

For each special condition:
1. Identify the requirement
2. Assess if it favors vendor or purchaser
3. Note any deadlines
4. Identify risks if not met
5. Suggest protections for buyer

Flag any unusual or onerous conditions."""
    }
    
    SYSTEM_PROMPT = """You are an expert property lawyer and conveyancer specializing in Australian property contracts.

Your role is to identify risks and potential issues that could affect the property buyer.

For each risk identified, provide:
1. Category (easement, settlement, buyer_obligation, heritage, flood, bushfire, strata, zoning, covenant, caveat, special_condition, financial, legal, property, other)
2. Severity (low, medium, high)
3. Clear title (5-10 words)
4. Detailed description
5. Exact clause reference if possible
6. Specific recommendation for the buyer
7. Plain English explanation (for non-lawyers)
8. Confidence level (0.0-1.0)
9. Legal implications

Be thorough but fair. Not every clause is a risk. Focus on genuine issues that could cost money or cause problems.

Always respond with valid JSON."""

    def __init__(
        self,
        anthropic_key: Optional[str] = None,
        openai_key: Optional[str] = None,
    ):
        self.anthropic_key = anthropic_key or settings.ANTHROPIC_API_KEY
        self.openai_key = openai_key or settings.OPENAI_API_KEY
        self._claude_client = None
        self._openai_client = None
    
    @property
    def claude_client(self) -> AsyncAnthropic:
        if self._claude_client is None:
            self._claude_client = AsyncAnthropic(api_key=self.anthropic_key)
        return self._claude_client
    
    @property
    def openai_client(self) -> AsyncOpenAI:
        if self._openai_client is None:
            self._openai_client = AsyncOpenAI(api_key=self.openai_key)
        return self._openai_client
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def detect_risks(
        self,
        text: str,
        extracted_fields: Dict[str, Any],
    ) -> List[DetectedRisk]:
        """
        Detect all risks in the contract.
        
        Args:
            text: Full contract text
            extracted_fields: Structured data from extraction
            
        Returns:
            List of DetectedRisk objects
        """
        logger.info("starting_risk_detection")
        
        # Run all risk detection prompts in parallel
        tasks = [
            self._detect_category_risks(text, category, prompt)
            for category, prompt in self.RISK_PROMPTS.items()
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Combine all risks
        all_risks = []
        risk_id = 0
        
        for result in results:
            if isinstance(result, list):
                for risk_data in result:
                    try:
                        risk = DetectedRisk(
                            id=f"risk_{risk_id}",
                            category=RiskCategory(risk_data.get("category", "other")),
                            severity=RiskSeverity(risk_data.get("severity", "medium")),
                            title=risk_data.get("title", "Unknown Risk"),
                            description=risk_data.get("description", ""),
                            clause_reference=risk_data.get("clause_reference", ""),
                            recommendation=risk_data.get("recommendation", ""),
                            plain_english=risk_data.get("plain_english", ""),
                            confidence=risk_data.get("confidence", 0.8),
                            legal_implications=risk_data.get("legal_implications", []),
                        )
                        all_risks.append(risk)
                        risk_id += 1
                    except Exception as e:
                        logger.warning("risk_parsing_failed", error=str(e))
        
        # Sort by severity (high first)
        severity_order = {"high": 0, "medium": 1, "low": 2}
        all_risks.sort(key=lambda r: severity_order.get(r.severity.value, 1))
        
        logger.info("risks_detected", count=len(all_risks))
        return all_risks
    
    async def _detect_category_risks(
        self,
        text: str,
        category: str,
        prompt: str,
    ) -> List[Dict[str, Any]]:
        """Detect risks for a specific category"""
        try:
            full_prompt = f"""{prompt}

CONTRACT TEXT:
{text[:8000]}

Return a JSON array of risks found. If no risks in this category, return [].

Format:
[
  {{
    "category": "{category}",
    "severity": "low|medium|high",
    "title": "Brief title",
    "description": "Detailed description",
    "clause_reference": "Clause X.X",
    "recommendation": "What buyer should do",
    "plain_english": "Simple explanation",
    "confidence": 0.9,
    "legal_implications": ["implication1", "implication2"]
  }}
]"""

            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=4000,
                messages=[{"role": "user", "content": full_prompt}],
            )
            
            content = response.content[0].text
            
            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            risks = json.loads(content.strip())
            return risks if isinstance(risks, list) else []
            
        except Exception as e:
            logger.warning(
                "category_risk_detection_failed",
                category=category,
                error=str(e),
            )
            return []
    
    async def search_risks(
        self,
        query: str,
        text: str,
    ) -> List[DetectedRisk]:
        """
        Search for specific risks using natural language query.
        Useful for targeted risk analysis.
        """
        prompt = f"""Search this contract for: {query}

CONTRACT TEXT:
{text[:8000]}

Return any risks or issues found related to the query as a JSON array."""

        try:
            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}],
            )
            
            content = response.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            
            risks_data = json.loads(content.strip())
            
            return [
                DetectedRisk(
                    id=f"risk_search_{i}",
                    category=RiskCategory(r.get("category", "other")),
                    severity=RiskSeverity(r.get("severity", "medium")),
                    title=r.get("title", ""),
                    description=r.get("description", ""),
                    clause_reference=r.get("clause_reference", ""),
                    recommendation=r.get("recommendation", ""),
                    plain_english=r.get("plain_english", ""),
                    confidence=r.get("confidence", 0.8),
                    legal_implications=r.get("legal_implications", []),
                )
                for i, r in enumerate(risks_data)
            ]
            
        except Exception as e:
            logger.error("risk_search_failed", error=str(e))
            return []


# Singleton instance
risk_detector = RiskDetector()
