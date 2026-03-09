"""
Step 7: Risk Scorer

Calculates overall risk score from 0-100.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import math
from app.core.logging import get_logger

logger = get_logger(__name__)


class RiskFactor(str, Enum):
    """Risk factors with weights"""
    # High impact factors
    HERITAGE_LISTING = ("heritage_listing", 15)
    FLOOD_ZONE = ("flood_zone", 12)
    BUSHFIRE_PRONE = ("bushfire_prone", 10)
    STRUCTURAL_ISSUES = ("structural_issues", 15)
    UNAPPROVED_BUILDING = ("unapproved_building", 12)
    ONGOING_DISPUTE = ("ongoing_dispute", 15)
    
    # Medium impact factors
    EASEMENT = ("easement", 5)
    COVENANT = ("covenant", 5)
    SHORT_SETTLEMENT = ("short_settlement", 6)
    HIGH_DEPOSIT = ("high_deposit", 4)
    STRATA_ISSUES = ("strata_issues", 6)
    SPECIAL_CONDITION_COUNT = ("special_condition_count", 3)
    
    # Low impact factors
    UNUSUAL_TERMS = ("unusual_terms", 2)
    MISSING_DOCUMENTS = ("missing_documents", 3)
    
    def __init__(self, factor_id: str, weight: int):
        self.factor_id = factor_id
        self.weight = weight


@dataclass
class RiskScoreBreakdown:
    """Detailed breakdown of risk score calculation"""
    base_score: int
    risk_adjustments: Dict[str, int]
    bonus_adjustments: Dict[str, int]
    final_score: int
    risk_level: str
    confidence: float
    explanation: str


class RiskScorer:
    """
    Step 7: Calculate risk score from 0-100.
    
    Lower scores = safer/less risky
    Higher scores = more risky
    
    Score Interpretation:
    - 0-30: Low risk (green)
    - 31-60: Medium risk (amber)
    - 61-100: High risk (red)
    """
    
    # Base score for any contract
    BASE_SCORE = 20  # Start with assumption of reasonable contract
    
    # Severity multipliers for detected risks
    SEVERITY_WEIGHTS = {
        "high": 12,
        "medium": 6,
        "low": 2,
    }
    
    # Category-specific weights
    CATEGORY_WEIGHTS = {
        "heritage": 1.5,
        "flood": 1.4,
        "bushfire": 1.3,
        "strata": 1.2,
        "easement": 0.8,
        "covenant": 0.8,
        "settlement": 0.9,
        "buyer_obligation": 0.7,
        "special_condition": 0.6,
    }
    
    # Bonuses (reduce risk)
    BONUSES = {
        "standard_contract": -5,  # Uses standard form
        "clear_title": -3,  # No caveats
        "long_settlement": -2,  # 60+ days
        "reasonable_deposit": -2,  # 10% deposit
        "section_32_complete": -5,  # Full disclosure
    }
    
    def calculate(
        self,
        detected_risks: List[Any],
        extracted_fields: Dict[str, Any],
        confidence_level: float = 1.0,
    ) -> RiskScoreBreakdown:
        """
        Calculate risk score from detected risks and extracted fields.
        
        Args:
            detected_risks: List of DetectedRisk objects (or dicts)
            extracted_fields: Structured data from extraction
            confidence_level: Confidence in the analysis (0-1)
            
        Returns:
            RiskScoreBreakdown with detailed scoring
        """
        logger.info("calculating_risk_score", risk_count=len(detected_risks))
        
        score = self.BASE_SCORE
        risk_adjustments = {}
        bonus_adjustments = {}
        
        # Process detected risks
        for risk in detected_risks:
            severity = risk.severity.value if hasattr(risk.severity, 'value') else str(risk.severity)
            category = risk.category.value if hasattr(risk.category, 'value') else str(risk.category)
            
            # Base adjustment from severity
            base_adjustment = self.SEVERITY_WEIGHTS.get(severity, 3)
            
            # Apply category weight
            category_weight = self.CATEGORY_WEIGHTS.get(category, 1.0)
            adjustment = int(base_adjustment * category_weight)
            
            # Add to score
            score += adjustment
            
            # Track adjustment
            key = f"{category}_{severity}"
            risk_adjustments[key] = risk_adjustments.get(key, 0) + adjustment
        
        # Check for specific risk factors in extracted fields
        score, field_adjustments = self._check_field_risks(extracted_fields)
        risk_adjustments.update(field_adjustments)
        
        # Apply bonuses
        bonuses = self._check_bonuses(extracted_fields, detected_risks)
        for bonus_name, bonus_value in bonuses.items():
            score += bonus_value
            bonus_adjustments[bonus_name] = bonus_value
        
        # Adjust for special conditions count
        special_conditions = extracted_fields.get("special_conditions", [])
        if len(special_conditions) > 5:
            adjustment = (len(special_conditions) - 5) * 2
            score += adjustment
            risk_adjustments["excessive_special_conditions"] = adjustment
        
        # Check for unusual settlement period
        settlement_period = extracted_fields.get("settlement_period")
        if settlement_period:
            if settlement_period < 30:
                score += 8
                risk_adjustments["very_short_settlement"] = 8
            elif settlement_period > 120:
                score += 3
                risk_adjustments["long_settlement"] = 3
        
        # Check deposit percentage
        deposit_pct = extracted_fields.get("deposit_percentage")
        if deposit_pct:
            if deposit_pct > 10:
                score += int((deposit_pct - 10) * 0.5)
                risk_adjustments["high_deposit"] = int((deposit_pct - 10) * 0.5)
        
        # Clamp score to 0-100
        score = max(0, min(100, score))
        
        # Calculate final score adjusted by confidence
        final_score = int(score * confidence_level + (50 * (1 - confidence_level)))
        final_score = max(0, min(100, final_score))
        
        # Determine risk level
        if final_score <= 30:
            risk_level = "low"
        elif final_score <= 60:
            risk_level = "medium"
        else:
            risk_level = "high"
        
        # Generate explanation
        explanation = self._generate_explanation(
            final_score,
            risk_level,
            risk_adjustments,
            bonus_adjustments,
            detected_risks,
        )
        
        logger.info(
            "risk_score_calculated",
            final_score=final_score,
            risk_level=risk_level,
            risk_factors=len(risk_adjustments),
        )
        
        return RiskScoreBreakdown(
            base_score=self.BASE_SCORE,
            risk_adjustments=risk_adjustments,
            bonus_adjustments=bonus_adjustments,
            final_score=final_score,
            risk_level=risk_level,
            confidence=confidence_level,
            explanation=explanation,
        )
    
    def _check_field_risks(
        self,
        fields: Dict[str, Any],
    ) -> tuple[int, Dict[str, int]]:
        """Check for risks in extracted fields"""
        score = 0
        adjustments = {}
        
        # Heritage
        if fields.get("heritage_restriction"):
            score += 15
            adjustments["heritage_listing"] = 15
        
        # Flood risk
        if fields.get("flood_risk"):
            score += 12
            adjustments["flood_zone"] = 12
        
        # Bushfire
        if fields.get("bushfire_risk"):
            score += 10
            adjustments["bushfire_prone"] = 10
        
        # Easements
        easements = fields.get("easements", [])
        if easements:
            adjustment = len(easements) * 3
            score += adjustment
            adjustments["easements"] = adjustment
        
        # Covenants
        covenants = fields.get("restrictive_covenants", [])
        if covenants:
            adjustment = len(covenants) * 4
            score += adjustment
            adjustments["covenants"] = adjustment
        
        # Caveats
        caveats = fields.get("caveats", [])
        if caveats:
            adjustment = len(caveats) * 8
            score += adjustment
            adjustments["caveats"] = adjustment
        
        # Strata issues
        if fields.get("strata_scheme"):
            levies = fields.get("strata_levies", 0)
            if levies and levies > 2000:  # High quarterly levies
                adjustment = int((levies - 2000) / 500)
                score += adjustment
                adjustments["high_strata_levies"] = adjustment
        
        return score, adjustments
    
    def _check_bonuses(
        self,
        fields: Dict[str, Any],
        risks: List[Any],
    ) -> Dict[str, int]:
        """Check for positive factors that reduce risk"""
        bonuses = {}
        
        # Reasonable deposit
        deposit_pct = fields.get("deposit_percentage")
        if deposit_pct and deposit_pct <= 10:
            bonuses["reasonable_deposit"] = -2
        
        # Reasonable settlement
        settlement = fields.get("settlement_period")
        if settlement and 45 <= settlement <= 90:
            bonuses["standard_settlement"] = -3
        
        # No caveats
        caveats = fields.get("caveats", [])
        if not caveats:
            bonuses["clear_title"] = -3
        
        # No high-severity risks
        high_risks = [r for r in risks if hasattr(r, 'severity') and r.severity.value == "high"]
        if not high_risks:
            bonuses["no_major_risks"] = -5
        
        return bonuses
    
    def _generate_explanation(
        self,
        score: int,
        risk_level: str,
        risk_adjustments: Dict[str, int],
        bonus_adjustments: Dict[str, int],
        risks: List[Any],
    ) -> str:
        """Generate human-readable explanation of the score"""
        
        if risk_level == "low":
            base = f"This contract has a low risk score of {score}/100. "
            base += "The contract appears to be relatively standard with no major red flags identified. "
        elif risk_level == "medium":
            base = f"This contract has a medium risk score of {score}/100. "
            base += "Some issues have been identified that warrant attention before proceeding. "
        else:
            base = f"This contract has a high risk score of {score}/100. "
            base += "Significant issues have been identified that require careful consideration. "
        
        # Top risk factors
        top_risks = sorted(
            risk_adjustments.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        if top_risks:
            factors = ", ".join([r[0].replace("_", " ") for r in top_risks])
            base += f"Key factors: {factors}. "
        
        # Recommendation
        if risk_level == "low":
            base += "Always have a conveyancer review before signing."
        elif risk_level == "medium":
            base += "We recommend discussing the identified issues with your conveyancer."
        else:
            base += "We strongly recommend consulting with a conveyancer before proceeding."
        
        return base


# Singleton instance
risk_scorer = RiskScorer()
