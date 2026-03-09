"""
Step 6: Plain English Explainer

Converts legal clauses into easy-to-understand explanations.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import json
import asyncio
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class PlainEnglishExplanation:
    """A plain English explanation of a legal clause"""
    original_clause: str
    explanation: str
    key_points: List[str]
    implications: List[str]
    action_required: str
    confidence: float


class PlainEnglishExplainer:
    """
    Step 6: Generate plain English explanations for legal clauses.
    
    Example:
    Legal clause:
    "The purchaser acknowledges the existence of drainage easement."
    
    AI explanation:
    "Sydney Water may access part of the land for drainage maintenance."
    """
    
    SYSTEM_PROMPT = """You are a legal translator who specializes in converting complex legal language into plain, easy-to-understand English for property buyers.

Your explanations must be:
1. Simple and clear - no legal jargon
2. Practical - what does this mean for the buyer?
3. Actionable - what should they do?
4. Accurate - don't oversimplify to the point of being wrong

Use everyday examples and analogies when helpful.

Always respond with valid JSON."""

    EXPLANATION_PROMPT = """Convert this legal clause into plain English.

LEGAL CLAUSE:
{clause}

CONTEXT (if available):
{context}

Provide:
1. A clear explanation in 1-2 sentences
2. Key points (what matters)
3. Implications for the buyer
4. Any action required

Return as JSON:
{{
  "explanation": "Simple explanation here",
  "key_points": ["point 1", "point 2"],
  "implications": ["implication 1", "implication 2"],
  "action_required": "What the buyer should do (or 'No action required')",
  "confidence": 0.9
}}"""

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
    async def explain(
        self,
        clause: str,
        context: Optional[str] = None,
    ) -> PlainEnglishExplanation:
        """
        Explain a legal clause in plain English.
        
        Args:
            clause: The legal text to explain
            context: Optional surrounding context
            
        Returns:
            PlainEnglishExplanation with simplified text
        """
        prompt = self.EXPLANATION_PROMPT.format(
            clause=clause,
            context=context or "No additional context provided",
        )
        
        try:
            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=1000,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": prompt}],
            )
            
            content = response.content[0].text
            
            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            elif "```" in content:
                content = content.split("```")[1].split("```")[0]
            
            data = json.loads(content.strip())
            
            return PlainEnglishExplanation(
                original_clause=clause,
                explanation=data.get("explanation", ""),
                key_points=data.get("key_points", []),
                implications=data.get("implications", []),
                action_required=data.get("action_required", "No action required"),
                confidence=data.get("confidence", 0.8),
            )
            
        except Exception as e:
            logger.error("explanation_failed", error=str(e))
            # Return basic explanation on failure
            return PlainEnglishExplanation(
                original_clause=clause,
                explanation="Unable to generate explanation. Please consult a conveyancer.",
                key_points=["Consult a legal professional for clarification"],
                implications=[],
                action_required="Consult a conveyancer",
                confidence=0.0,
            )
    
    async def explain_batch(
        self,
        clauses: List[Dict[str, str]],
    ) -> List[PlainEnglishExplanation]:
        """
        Explain multiple clauses in parallel.
        
        Args:
            clauses: List of dicts with 'clause' and optional 'context' keys
            
        Returns:
            List of PlainEnglishExplanation objects
        """
        tasks = [
            self.explain(c["clause"], c.get("context"))
            for c in clauses
        ]
        return await asyncio.gather(*tasks)
    
    async def generate_summary(
        self,
        risks: List[Dict[str, Any]],
        extracted_fields: Dict[str, Any],
    ) -> str:
        """
        Generate an overall summary of the contract analysis.
        
        Args:
            risks: List of detected risks
            extracted_fields: Structured data from extraction
            
        Returns:
            Plain English summary paragraph
        """
        risk_text = "\n".join([
            f"- {r.get('title')}: {r.get('severity')} severity"
            for r in risks[:10]  # Top 10 risks
        ])
        
        purchase_price = extracted_fields.get('purchase_price', 0) or 0
        property_address = extracted_fields.get('property_address', 'Unknown address')
        
        prompt = f"""Write a clear, conversational summary of this property contract analysis for the buyer.

PROPERTY: {property_address}
PURCHASE PRICE: ${purchase_price:,.0f}

KEY RISKS IDENTIFIED:
{risk_text}

Write 3-5 sentences that:
1. Give an overall assessment
2. Highlight the most important issues
3. Provide a clear recommendation

Be helpful and reassuring, but honest. Write in plain English, like explaining to a friend."""

        try:
            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                messages=[{"role": "user", "content": prompt}],
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error("summary_generation_failed", error=str(e))
            return "This contract has been analyzed for risks and issues. Please review the detailed findings below."
    
    async def simplify_special_condition(
        self,
        condition_text: str,
        condition_number: str,
    ) -> Dict[str, Any]:
        """
        Simplify a specific special condition.
        
        Returns structured data with:
        - What it means
        - What the buyer needs to do
        - Deadline if any
        - Risk level
        """
        prompt = f"""Analyze this special condition and explain it in plain terms.

SPECIAL CONDITION {condition_number}:
{condition_text}

Return as JSON:
{{
  "summary": "One sentence summary",
  "what_it_means": "Plain English explanation",
  "buyer_action_required": "What buyer must do",
  "deadline": "Deadline if any, or null",
  "risk_level": "low|medium|high",
  "tips": ["tip 1", "tip 2"]
}}"""

        try:
            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=800,
                messages=[{"role": "user", "content": prompt}],
            )
            
            content = response.content[0].text
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0]
            
            return json.loads(content.strip())
            
        except Exception as e:
            logger.error("special_condition_simplification_failed", error=str(e))
            return {
                "summary": "Unable to simplify this condition",
                "what_it_means": condition_text,
                "buyer_action_required": "Consult your conveyancer",
                "deadline": None,
                "risk_level": "medium",
                "tips": ["Have a conveyancer review this condition"],
            }


# Singleton instance
plain_english_explainer = PlainEnglishExplainer()
