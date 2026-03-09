"""
Step 3: Field Extractor

Extracts structured fields from contract text using LLM.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import json
import asyncio
from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from tenacity import retry, stop_after_attempt, wait_exponential
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ExtractedFields:
    """Structured data extracted from contract"""
    # Property details
    property_address: Optional[str] = None
    lot_number: Optional[str] = None
    plan_number: Optional[str] = None
    
    # Title details
    title_type: Optional[str] = None  # Torrens, Strata, etc.
    title_reference: Optional[str] = None
    volume: Optional[str] = None
    folio: Optional[str] = None
    
    # Financial terms
    purchase_price: Optional[float] = None
    deposit_amount: Optional[float] = None
    deposit_percentage: Optional[float] = None
    deposit_due_date: Optional[datetime] = None
    balance_payable: Optional[float] = None
    
    # Settlement terms
    settlement_period: Optional[int] = None  # days
    settlement_date: Optional[datetime] = None
    settlement_location: Optional[str] = None
    settlement_location: Optional[str] = None
    
    # Parties
    vendor_name: Optional[str] = None
    purchaser_name: Optional[str] = None
    vendor_agent: Optional[str] = None
    purchaser_agent: Optional[str] = None
    
    # Property characteristics
    land_area: Optional[float] = None
    building_area: Optional[float] = None
    zoning: Optional[str] = None
    
    # Encumbrances and restrictions
    easements: List[Dict[str, str]] = field(default_factory=list)
    restrictive_covenants: List[str] = field(default_factory=list)
    caveats: List[str] = field(default_factory=list)
    
    # Risk factors
    bushfire_risk: Optional[bool] = None
    flood_risk: Optional[bool] = None
    heritage_restriction: Optional[bool] = None
    
    # Strata specific
    strata_scheme: Optional[bool] = None
    strata_plan_number: Optional[str] = None
    strata_levies: Optional[float] = None
    
    # Settlement
    settlement_location: Optional[str] = None
    
    # Special conditions
    special_conditions: List[Dict[str, str]] = field(default_factory=list)
    
    # Attachments
    attachments: List[str] = field(default_factory=list)
    
    # Metadata
    confidence_score: float = 0.0
    extraction_timestamp: datetime = field(default_factory=datetime.utcnow)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "property_address": self.property_address,
            "lot_number": self.lot_number,
            "plan_number": self.plan_number,
            "title_type": self.title_type,
            "title_reference": self.title_reference,
            "purchase_price": self.purchase_price,
            "deposit_amount": self.deposit_amount,
            "deposit_percentage": self.deposit_percentage,
            "settlement_period": self.settlement_period,
            "settlement_date": self.settlement_date.isoformat() if self.settlement_date else None,
            "vendor_name": self.vendor_name,
            "purchaser_name": self.purchaser_name,
            "land_area": self.land_area,
            "zoning": self.zoning,
            "easements": self.easements,
            "restrictive_covenants": self.restrictive_covenants,
            "bushfire_risk": self.bushfire_risk,
            "flood_risk": self.flood_risk,
            "heritage_restriction": self.heritage_restriction,
            "strata_scheme": self.strata_scheme,
            "strata_levies": self.strata_levies,
            "special_conditions": self.special_conditions,
            "attachments": self.attachments,
            "confidence_score": self.confidence_score,
        }


class FieldExtractor:
    """
    Step 3: Extract structured fields from contract using LLM.
    
    Uses GPT-4 for extraction with fallback to Claude.
    """
    
    EXTRACTION_SCHEMA = {
        "type": "object",
        "properties": {
            "property_address": {"type": "string"},
            "lot_number": {"type": "string"},
            "plan_number": {"type": "string"},
            "title_type": {"type": "string"},
            "title_reference": {"type": "string"},
            "volume": {"type": "string"},
            "folio": {"type": "string"},
            "purchase_price": {"type": "number"},
            "deposit_amount": {"type": "number"},
            "deposit_percentage": {"type": "number"},
            "deposit_due_date": {"type": "string"},
            "settlement_period_days": {"type": "integer"},
            "settlement_date": {"type": "string"},
            "settlement_location": {"type": "string"},
            "vendor_name": {"type": "string"},
            "purchaser_name": {"type": "string"},
            "vendor_agent": {"type": "string"},
            "purchaser_agent": {"type": "string"},
            "land_area_sqm": {"type": "number"},
            "building_area_sqm": {"type": "number"},
            "zoning": {"type": "string"},
            "easements": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "type": {"type": "string"},
                        "description": {"type": "string"},
                        "beneficiary": {"type": "string"},
                    }
                }
            },
            "restrictive_covenants": {
                "type": "array",
                "items": {"type": "string"}
            },
            "caveats": {
                "type": "array",
                "items": {"type": "string"}
            },
            "bushfire_prone_area": {"type": "boolean"},
            "flood_affected_area": {"type": "boolean"},
            "heritage_listed": {"type": "boolean"},
            "strata_scheme": {"type": "boolean"},
            "strata_plan_number": {"type": "string"},
            "strata_quarterly_levies": {"type": "number"},
            "special_conditions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "number": {"type": "string"},
                        "title": {"type": "string"},
                        "summary": {"type": "string"},
                        "risk_level": {"type": "string", "enum": ["low", "medium", "high"]},
                    }
                }
            },
            "attachments": {
                "type": "array",
                "items": {"type": "string"}
            },
        }
    }
    
    SYSTEM_PROMPT = """You are an expert conveyancer analyzing Australian property contracts of sale.
Your task is to extract structured data accurately.

IMPORTANT:
- Extract only information explicitly stated in the contract
- Use null for fields where information is not found
- For amounts, extract numeric values only (no currency symbols)
- For dates, use YYYY-MM-DD format
- Identify all easements, covenants, and special conditions
- Assess risk levels honestly based on standard conveyancing practice

Always respond with valid JSON matching the schema exactly."""

    def __init__(
        self,
        openai_key: Optional[str] = None,
        anthropic_key: Optional[str] = None,
        model: str = "gpt-4-turbo-preview",
    ):
        self.openai_key = openai_key or settings.OPENAI_API_KEY
        self.anthropic_key = anthropic_key or settings.ANTHROPIC_API_KEY
        self.model = model
        self._openai_client = None
        self._anthropic_client = None
    
    @property
    def openai_client(self) -> AsyncOpenAI:
        if self._openai_client is None:
            self._openai_client = AsyncOpenAI(api_key=self.openai_key)
        return self._openai_client
    
    @property
    def anthropic_client(self) -> AsyncAnthropic:
        if self._anthropic_client is None:
            self._anthropic_client = AsyncAnthropic(api_key=self.anthropic_key)
        return self._anthropic_client
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
    )
    async def extract(self, text: str) -> ExtractedFields:
        """
        Extract structured fields from contract text.
        
        Args:
            text: Contract text to analyze
            
        Returns:
            ExtractedFields with all extracted data
        """
        logger.info("starting_field_extraction", text_length=len(text))
        
        # Truncate text if too long
        max_chars = 15000
        if len(text) > max_chars:
            # Take first and last portions
            text = text[:max_chars//2] + "\n...\n" + text[-max_chars//2:]
        
        try:
            # Try OpenAI first
            result = await self._extract_with_openai(text)
            logger.info("extraction_complete", fields_count=len([k for k, v in result.items() if v is not None]))
            return self._parse_result(result)
        except Exception as e:
            logger.warning("openai_extraction_failed", error=str(e))
            try:
                # Fallback to Claude
                result = await self._extract_with_claude(text)
                return self._parse_result(result)
            except Exception as e2:
                logger.error("all_extraction_failed", error=str(e2))
                # Return empty fields
                return ExtractedFields(confidence_score=0.0)
    
    async def _extract_with_openai(self, text: str) -> Dict[str, Any]:
        """Extract using GPT-4"""
        prompt = f"""Analyze this Australian property contract and extract structured information.

CONTRACT TEXT:
{text}

Extract all available information and return as JSON matching this schema:
{json.dumps(self.EXTRACTION_SCHEMA, indent=2)}

Return ONLY valid JSON, no additional text."""

        response = await self.openai_client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
            max_tokens=4000,
        )
        
        return json.loads(response.choices[0].message.content)
    
    async def _extract_with_claude(self, text: str) -> Dict[str, Any]:
        """Extract using Claude as fallback"""
        prompt = f"""{self.SYSTEM_PROMPT}

CONTRACT TEXT:
{text}

Extract all available information and return as JSON matching the schema.
Return ONLY valid JSON, no additional text or markdown."""

        response = await self.anthropic_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )
        
        content = response.content[0].text
        # Remove markdown if present
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0]
        return json.loads(content.strip())
    
    def _parse_result(self, data: Dict[str, Any]) -> ExtractedFields:
        """Parse extraction result into ExtractedFields"""
        # Calculate confidence based on fields populated
        total_fields = len([k for k, v in data.items() if v is not None and v != []])
        confidence = min(total_fields / 30, 1.0)  # Max confidence when 30+ fields populated
        
        # Parse dates
        settlement_date = None
        if data.get("settlement_date"):
            try:
                settlement_date = datetime.strptime(data["settlement_date"], "%Y-%m-%d")
            except:
                pass
        
        deposit_due_date = None
        if data.get("deposit_due_date"):
            try:
                deposit_due_date = datetime.strptime(data["deposit_due_date"], "%Y-%m-%d")
            except:
                pass
        
        return ExtractedFields(
            property_address=data.get("property_address"),
            lot_number=data.get("lot_number"),
            plan_number=data.get("plan_number"),
            title_type=data.get("title_type"),
            title_reference=data.get("title_reference"),
            volume=data.get("volume"),
            folio=data.get("folio"),
            purchase_price=data.get("purchase_price"),
            deposit_amount=data.get("deposit_amount"),
            deposit_percentage=data.get("deposit_percentage"),
            deposit_due_date=deposit_due_date,
            settlement_period=data.get("settlement_period_days"),
            settlement_date=settlement_date,
            settlement_location=data.get("settlement_location"),
            settlement_location=data.get("settlement_location"),
            vendor_name=data.get("vendor_name"),
            purchaser_name=data.get("purchaser_name"),
            vendor_agent=data.get("vendor_agent"),
            purchaser_agent=data.get("purchaser_agent"),
            land_area=data.get("land_area_sqm"),
            building_area=data.get("building_area_sqm"),
            zoning=data.get("zoning"),
            easements=data.get("easements", []),
            restrictive_covenants=data.get("restrictive_covenants", []),
            caveats=data.get("caveats", []),
            bushfire_risk=data.get("bushfire_prone_area"),
            flood_risk=data.get("flood_affected_area"),
            heritage_restriction=data.get("heritage_listed"),
            strata_scheme=data.get("strata_scheme"),
            strata_plan_number=data.get("strata_plan_number"),
            strata_levies=data.get("strata_quarterly_levies"),
            special_conditions=data.get("special_conditions", []),
            attachments=data.get("attachments", []),
            confidence_score=confidence,
        )
    
    async def extract_section(
        self,
        text: str,
        section_type: str,
    ) -> Dict[str, Any]:
        """
        Extract fields from a specific section.
        Useful for targeted extraction.
        """
        prompt = f"""Extract all relevant information from this {section_type} section of a property contract.

SECTION TEXT:
{text[:3000]}

Return as JSON with relevant fields only."""

        response = await self.openai_client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "Extract structured data from contract sections."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            response_format={"type": "json_object"},
        )
        
        return json.loads(response.choices[0].message.content)


# Singleton instance
field_extractor = FieldExtractor()
