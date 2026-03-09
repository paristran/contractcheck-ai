"""
Conveyancer Report Generator

Generates professional conveyancer-style analysis reports
in the format that property buyers expect.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings
from app.core.logging import get_logger
from app.pipeline.extractor import ExtractedFields
from app.pipeline.risk_detector import DetectedRisk, RiskSeverity
from app.pipeline.scorer import RiskScoreBreakdown

logger = get_logger(__name__)


@dataclass
class ConveyancerReport:
    """
    Professional conveyancer-style analysis report.
    
    Format matches what buyers expect from a human conveyancer.
    """
    # Header
    property_address: str
    analysis_date: datetime
    risk_score: int
    risk_level: str
    
    # Key Risks Section
    key_risks: List[str]
    high_priority_items: List[str]
    
    # Financial Terms Section
    financial_terms: Dict[str, Any]
    
    # Legal Issues Section
    legal_issues: List[str]
    unusual_clauses: List[str]
    
    # Environmental Issues Section
    environmental_issues: Dict[str, Any]
    
    # Plain English Summary
    plain_english_summary: str
    
    # Additional Details
    title_restrictions: List[str]
    easements: List[Dict[str, str]]
    special_conditions: List[Dict[str, Any]]
    settlement_terms: Dict[str, Any]
    
    # Recommendations
    recommendations: List[str]
    next_steps: List[str]
    
    # Confidence
    confidence_score: float
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON response"""
        return {
            "risk_score": self.risk_score,
            "risk_level": self.risk_level,
            "key_risks": self.key_risks,
            "high_priority_items": self.high_priority_items,
            "financial_terms": self.financial_terms,
            "legal_issues": self.legal_issues,
            "unusual_clauses": self.unusual_clauses,
            "environmental_issues": self.environmental_issues,
            "plain_english_summary": self.plain_english_summary,
            "title_restrictions": self.title_restrictions,
            "easements": self.easements,
            "special_conditions": self.special_conditions,
            "settlement_terms": self.settlement_terms,
            "recommendations": self.recommendations,
            "next_steps": self.next_steps,
            "confidence_score": self.confidence_score,
            "property_address": self.property_address,
            "analysis_date": self.analysis_date.isoformat(),
        }
    
    def to_text(self) -> str:
        """Generate plain text report in conveyancer format"""
        lines = []
        
        # Header
        lines.append("=" * 60)
        lines.append("CONTRACT OF SALE - RISK ANALYSIS REPORT")
        lines.append("=" * 60)
        lines.append("")
        lines.append(f"Property: {self.property_address}")
        lines.append(f"Analysis Date: {self.analysis_date.strftime('%d %B %Y')}")
        lines.append("")
        
        # Risk Score
        lines.append("-" * 60)
        lines.append(f"RISK SCORE: {self.risk_score}/100 ({self.risk_level.upper()})")
        lines.append("-" * 60)
        lines.append("")
        
        # Key Risks
        lines.append("KEY RISKS:")
        for risk in self.key_risks:
            lines.append(f"• {risk}")
        lines.append("")
        
        # High Priority Items
        if self.high_priority_items:
            lines.append("HIGH PRIORITY ITEMS:")
            for item in self.high_priority_items:
                lines.append(f"⚠️  {item}")
            lines.append("")
        
        # Financial Terms
        lines.append("FINANCIAL TERMS:")
        ft = self.financial_terms
        if ft.get("purchase_price"):
            lines.append(f"• Purchase Price: ${ft['purchase_price']:,.0f}")
        if ft.get("deposit_amount"):
            lines.append(f"• Deposit: ${ft['deposit_amount']:,.0f} ({ft.get('deposit_percentage', 'N/A')}%)")
        if ft.get("settlement_period"):
            lines.append(f"• Settlement Period: {ft['settlement_period']} days")
        if ft.get("settlement_date"):
            lines.append(f"• Settlement Date: {ft['settlement_date']}")
        lines.append("")
        
        # Legal Issues
        if self.legal_issues:
            lines.append("LEGAL ISSUES:")
            for issue in self.legal_issues:
                lines.append(f"• {issue}")
            lines.append("")
        
        # Unusual Clauses
        if self.unusual_clauses:
            lines.append("UNUSUAL CLAUSES:")
            for clause in self.unusual_clauses:
                lines.append(f"• {clause}")
            lines.append("")
        
        # Environmental Issues
        env = self.environmental_issues
        if any(env.values()):
            lines.append("ENVIRONMENTAL ISSUES:")
            if env.get("flood_risk"):
                lines.append(f"• Flood Risk: {env['flood_risk']}")
            if env.get("bushfire_risk"):
                lines.append(f"• Bushfire Risk: {env['bushfire_risk']}")
            if env.get("heritage_restriction"):
                lines.append(f"• Heritage: {env['heritage_restriction']}")
            lines.append("")
        
        # Easements
        if self.easements:
            lines.append("EASEMENTS:")
            for easement in self.easements:
                lines.append(f"• {easement.get('type', 'Unknown')}: {easement.get('description', 'No description')}")
            lines.append("")
        
        # Special Conditions
        if self.special_conditions:
            lines.append("SPECIAL CONDITIONS:")
            for sc in self.special_conditions:
                severity_marker = {
                    "high": "🔴",
                    "medium": "🟡",
                    "low": "🟢",
                }.get(sc.get("risk_level", "low"), "•")
                lines.append(f"{severity_marker} {sc.get('number', '?')}. {sc.get('title', 'Unknown')}")
                if sc.get("summary"):
                    lines.append(f"   {sc['summary']}")
            lines.append("")
        
        # Plain English Summary
        lines.append("-" * 60)
        lines.append("PLAIN ENGLISH SUMMARY:")
        lines.append("-" * 60)
        lines.append(self.plain_english_summary)
        lines.append("")
        
        # Recommendations
        lines.append("RECOMMENDATIONS:")
        for i, rec in enumerate(self.recommendations, 1):
            lines.append(f"{i}. {rec}")
        lines.append("")
        
        # Next Steps
        lines.append("NEXT STEPS:")
        for step in self.next_steps:
            lines.append(f"□ {step}")
        lines.append("")
        
        # Footer
        lines.append("=" * 60)
        lines.append(f"Confidence Score: {self.confidence_score:.0%}")
        lines.append("")
        lines.append("Disclaimer: This analysis is AI-generated and does not constitute")
        lines.append("legal advice. Always consult a qualified conveyancer before")
        lines.append("making property decisions.")
        lines.append("=" * 60)
        
        return "\n".join(lines)


class ConveyanceAnalyzer:
    """
    Generates conveyancer-style analysis reports.
    
    Analyzes:
    - Property details
    - Financial terms
    - Title restrictions
    - Easements
    - Special conditions
    - Settlement terms
    - Environmental risks
    
    Output:
    - Risk Score: 0-100
    - Key Risks
    - Financial Terms
    - Legal Issues
    - Environmental Issues
    - Plain English Summary
    """
    
    SYSTEM_PROMPT = """You are an experienced Australian property conveyancer with 20+ years of experience.

Your job is to analyze Contracts of Sale and identify risks for property buyers.

You must be:
- Thorough but concise
- Practical and actionable
- Accurate and fair
- Clear in your explanations

Always consider:
1. What could cost the buyer money?
2. What could delay settlement?
3. What could limit property use?
4. What could affect resale value?
5. What requires immediate action?

Respond in a professional but accessible tone."""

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
    
    async def generate_report(
        self,
        extracted_fields: ExtractedFields,
        detected_risks: List[DetectedRisk],
        risk_score: RiskScoreBreakdown,
        contract_text: Optional[str] = None,
    ) -> ConveyancerReport:
        """
        Generate a complete conveyancer-style report.
        
        Args:
            extracted_fields: Structured data from pipeline
            detected_risks: List of detected risks
            risk_score: Calculated risk score breakdown
            contract_text: Optional full contract text for deeper analysis
            
        Returns:
            ConveyancerReport with all sections populated
        """
        logger.info("generating_conveyancer_report")
        
        # Extract key risks
        key_risks = self._extract_key_risks(detected_risks)
        high_priority = [r.title for r in detected_risks if r.severity == RiskSeverity.HIGH]
        
        # Format financial terms
        financial_terms = self._format_financial_terms(extracted_fields)
        
        # Extract legal issues
        legal_issues = self._extract_legal_issues(detected_risks, extracted_fields)
        unusual_clauses = await self._find_unusual_clauses(extracted_fields, contract_text)
        
        # Format environmental issues
        environmental = self._format_environmental(extracted_fields, detected_risks)
        
        # Generate plain English summary
        plain_english = await self._generate_plain_english_summary(
            extracted_fields,
            detected_risks,
            risk_score,
        )
        
        # Extract title restrictions
        title_restrictions = self._extract_title_restrictions(extracted_fields, detected_risks)
        
        # Format easements
        easements = extracted_fields.easements if extracted_fields.easements else []
        
        # Format special conditions
        special_conditions = self._format_special_conditions(extracted_fields, detected_risks)
        
        # Format settlement terms
        settlement_terms = self._format_settlement_terms(extracted_fields)
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(
            detected_risks,
            extracted_fields,
            risk_score,
        )
        
        # Generate next steps
        next_steps = self._generate_next_steps(detected_risks, extracted_fields)
        
        return ConveyancerReport(
            property_address=extracted_fields.property_address or "Address not specified",
            analysis_date=datetime.utcnow(),
            risk_score=risk_score.final_score,
            risk_level=risk_score.risk_level,
            key_risks=key_risks,
            high_priority_items=high_priority,
            financial_terms=financial_terms,
            legal_issues=legal_issues,
            unusual_clauses=unusual_clauses,
            environmental_issues=environmental,
            plain_english_summary=plain_english,
            title_restrictions=title_restrictions,
            easements=easements,
            special_conditions=special_conditions,
            settlement_terms=settlement_terms,
            recommendations=recommendations,
            next_steps=next_steps,
            confidence_score=extracted_fields.confidence_score if extracted_fields else 0.5,
        )
    
    def _extract_key_risks(self, risks: List[DetectedRisk]) -> List[str]:
        """Extract top risks as bullet points"""
        # Sort by severity
        severity_order = {"high": 0, "medium": 1, "low": 2}
        sorted_risks = sorted(
            risks,
            key=lambda r: severity_order.get(r.severity.value, 1)
        )
        
        # Take top 10 and format
        key_risks = []
        for risk in sorted_risks[:10]:
            severity_label = f"[{risk.severity.value.upper()}]"
            key_risks.append(f"{severity_label} {risk.title}: {risk.description[:100]}")
        
        return key_risks
    
    def _format_financial_terms(self, fields: ExtractedFields) -> Dict[str, Any]:
        """Format financial terms section"""
        return {
            "purchase_price": fields.purchase_price,
            "deposit_amount": fields.deposit_amount,
            "deposit_percentage": fields.deposit_percentage,
            "settlement_period": fields.settlement_period,
            "settlement_date": fields.settlement_date.strftime("%d %B %Y") if fields.settlement_date else None,
            "balance_payable": fields.purchase_price - fields.deposit_amount if fields.purchase_price and fields.deposit_amount else None,
        }
    
    def _extract_legal_issues(
        self,
        risks: List[DetectedRisk],
        fields: ExtractedFields,
    ) -> List[str]:
        """Extract legal issues from risks and fields"""
        issues = []
        
        # From risks
        legal_categories = {"legal", "covenant", "caveat", "buyer_obligation"}
        for risk in risks:
            cat = risk.category.value if hasattr(risk.category, 'value') else str(risk.category)
            if cat in legal_categories:
                issues.append(risk.title)
        
        # From fields
        if fields.caveats:
            issues.append(f"Caveat(s) on title: {len(fields.caveats)}")
        
        if fields.restrictive_covenants:
            issues.append(f"Restrictive covenant(s): {len(fields.restrictive_covenants)}")
        
        return issues[:10]  # Limit to 10
    
    async def _find_unusual_clauses(
        self,
        fields: ExtractedFields,
        contract_text: Optional[str],
    ) -> List[str]:
        """Find unusual or non-standard clauses"""
        unusual = []
        
        # Check special conditions for unusual terms
        for sc in fields.special_conditions:
            if sc.get("risk_level") in ["high", "medium"]:
                unusual.append(f"Special Condition {sc.get('number', '?')}: {sc.get('title', 'Unknown')}")
        
        # Use AI to find more if contract text available
        if contract_text and len(unusual) < 3:
            try:
                prompt = f"""Find any unusual or non-standard clauses in this contract excerpt.

Look for:
- Clauses that heavily favor the vendor
- Unusual timeframes
- Hidden costs or penalties
- Uncommon restrictions

Contract excerpt:
{contract_text[:5000]}

Return as JSON array of clause descriptions. Maximum 5 items."""

                response = await self.claude_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=1000,
                    messages=[{"role": "user", "content": prompt}],
                )
                
                content = response.content[0].text
                # Try to parse JSON
                import json
                if "[" in content:
                    json_str = content[content.find("["):content.rfind("]")+1]
                    ai_unusual = json.loads(json_str)
                    unusual.extend(ai_unusual[:3])
            except Exception as e:
                logger.warning("unusual_clause_detection_failed", error=str(e))
        
        return unusual
    
    def _format_environmental(
        self,
        fields: ExtractedFields,
        risks: List[DetectedRisk],
    ) -> Dict[str, Any]:
        """Format environmental issues section"""
        env = {
            "flood_risk": None,
            "bushfire_risk": None,
            "heritage_restriction": None,
        }
        
        # From fields
        if fields.bushfire_risk is not None:
            env["bushfire_risk"] = "Yes - Bushfire prone area" if fields.bushfire_risk else "No"
        
        if fields.flood_risk is not None:
            env["flood_risk"] = "Yes - Flood affected area" if fields.flood_risk else "No"
        
        if fields.heritage_restriction is not None:
            env["heritage_restriction"] = "Yes - Heritage restrictions apply" if fields.heritage_restriction else "No"
        
        # From risks
        for risk in risks:
            cat = risk.category.value if hasattr(risk.category, 'value') else str(risk.category)
            if cat == "flood" and not env["flood_risk"]:
                env["flood_risk"] = risk.plain_english or "Potential flood risk identified"
            elif cat == "bushfire" and not env["bushfire_risk"]:
                env["bushfire_risk"] = risk.plain_english or "Bushfire prone area"
            elif cat == "heritage" and not env["heritage_restriction"]:
                env["heritage_restriction"] = risk.plain_english or "Heritage restrictions may apply"
        
        return env
    
    async def _generate_plain_english_summary(
        self,
        fields: ExtractedFields,
        risks: List[DetectedRisk],
        score: RiskScoreBreakdown,
    ) -> str:
        """Generate plain English summary for the buyer"""
        
        # Build context
        risk_summary = "\n".join([
            f"- [{r.severity.value}] {r.title}"
            for r in risks[:8]
        ])
        
        prompt = f"""Write a plain English summary of this property contract analysis for a home buyer.

PROPERTY: {fields.property_address or 'Address not specified'}
PURCHASE PRICE: ${fields.purchase_price:,.0f if fields.purchase_price else 0}
RISK SCORE: {score.final_score}/100 ({score.risk_level})

KEY ISSUES FOUND:
{risk_summary if risks else "No significant issues identified"}

Write 4-6 sentences that:
1. Give an overall assessment of the contract
2. Explain the most important issues in simple terms
3. Highlight anything that needs attention before signing
4. Provide a clear recommendation

Use everyday language. Avoid legal jargon. Write as if explaining to a friend who is buying their first home."""

        try:
            response = await self.claude_client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=500,
                system="You are a helpful conveyancer explaining contracts to first-time buyers in plain English.",
                messages=[{"role": "user", "content": prompt}],
            )
            
            return response.content[0].text
            
        except Exception as e:
            logger.error("summary_generation_failed", error=str(e))
            return score.explanation  # Fallback to scorer's explanation
    
    def _extract_title_restrictions(
        self,
        fields: ExtractedFields,
        risks: List[DetectedRisk],
    ) -> List[str]:
        """Extract title restrictions"""
        restrictions = []
        
        # From fields
        if fields.restrictive_covenants:
            restrictions.extend(fields.restrictive_covenants)
        
        if fields.caveats:
            restrictions.extend([f"Caveat: {c}" for c in fields.caveats])
        
        # From risks
        for risk in risks:
            cat = risk.category.value if hasattr(risk.category, 'value') else str(risk.category)
            if cat in ["covenant", "caveat", "easement"]:
                restrictions.append(risk.title)
        
        return list(set(restrictions))[:10]  # Dedupe and limit
    
    def _format_special_conditions(
        self,
        fields: ExtractedFields,
        risks: List[DetectedRisk],
    ) -> List[Dict[str, Any]]:
        """Format special conditions section"""
        conditions = []
        
        # From fields
        for sc in fields.special_conditions:
            conditions.append({
                "number": sc.get("number", "?"),
                "title": sc.get("title", "Unknown"),
                "summary": sc.get("summary", ""),
                "risk_level": sc.get("risk_level", "low"),
            })
        
        # From risks
        for risk in risks:
            cat = risk.category.value if hasattr(risk.category, 'value') else str(risk.category)
            if cat == "special_condition" and risk.clause_reference:
                conditions.append({
                    "number": risk.clause_reference,
                    "title": risk.title,
                    "summary": risk.plain_english or risk.description[:150],
                    "risk_level": risk.severity.value,
                })
        
        return conditions[:15]  # Limit
    
    def _format_settlement_terms(self, fields: ExtractedFields) -> Dict[str, Any]:
        """Format settlement terms section"""
        terms = {
            "settlement_period_days": fields.settlement_period,
            "settlement_date": fields.settlement_date.strftime("%d %B %Y") if fields.settlement_date else None,
            "settlement_location": fields.settlement_location,
        }
        
        # Add assessment
        if fields.settlement_period:
            if fields.settlement_period < 30:
                terms["assessment"] = "Short - may require quick finance approval"
            elif fields.settlement_period > 90:
                terms["assessment"] = "Extended - standard is 30-60 days"
            else:
                terms["assessment"] = "Standard timeframe"
        
        return terms
    
    async def _generate_recommendations(
        self,
        risks: List[DetectedRisk],
        fields: ExtractedFields,
        score: RiskScoreBreakdown,
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Based on risk level
        if score.risk_level == "high":
            recommendations.append("Have a solicitor review this contract before signing")
        elif score.risk_level == "medium":
            recommendations.append("Discuss identified issues with your conveyancer")
        
        # Based on specific issues
        if fields.heritage_restriction:
            recommendations.append("Check heritage restrictions before planning renovations")
        
        if fields.flood_risk:
            recommendations.append("Obtain flood certificate and check insurance costs")
        
        if fields.bushfire_risk:
            recommendations.append("Review bushfire attack level (BAL) requirements")
        
        if fields.strata_scheme:
            recommendations.append("Review strata records, meeting minutes, and financials")
        
        if fields.settlement_period and fields.settlement_period < 30:
            recommendations.append("Confirm finance can be approved within short settlement period")
        
        # From high severity risks
        high_risks = [r for r in risks if r.severity == RiskSeverity.HIGH]
        if high_risks:
            recommendations.append(f"Address {len(high_risks)} high-priority issue(s) before proceeding")
        
        # From risk recommendations
        for risk in risks[:5]:
            if risk.recommendation and risk.recommendation not in recommendations:
                recommendations.append(risk.recommendation)
        
        return recommendations[:8]  # Limit to 8
    
    def _generate_next_steps(
        self,
        risks: List[DetectedRisk],
        fields: ExtractedFields,
    ) -> List[str]:
        """Generate checklist of next steps"""
        steps = [
            "Review this analysis with your conveyancer",
            "Verify all extracted information matches the contract",
        ]
        
        # Conditional steps
        if fields.strata_scheme:
            steps.append("Order strata inspection report")
        
        if not fields.flood_risk and not fields.bushfire_risk:
            steps.append("Confirm environmental status with council")
        
        if fields.settlement_period and fields.settlement_period < 42:
            steps.append("Contact lender immediately about finance timeline")
        
        steps.extend([
            "Obtain building and pest inspection",
            "Review Section 32 vendor statement",
            "Confirm finance pre-approval",
            "Prepare for settlement",
        ])
        
        return steps[:10]


# Singleton instance
conveyance_analyzer = ConveyanceAnalyzer()
