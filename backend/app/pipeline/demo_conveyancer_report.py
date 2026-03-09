"""
Example: Conveyancer Report Demo

Shows the complete conveyancer-style report output.
"""
import asyncio
from app.pipeline import (
    ContractPipeline,
    ExtractedFields,
    DetectedRisk,
    RiskSeverity,
    RiskCategory,
)
from app.pipeline.conveyancer_report import ConveyanceAnalyzer
from app.pipeline.scorer import RiskScorer
from datetime import datetime


async def demo_with_sample_data():
    """
    Demonstrate conveyancer report with sample data.
    No API calls - just shows the output format.
    """
    
    # Create sample extracted fields
    fields = ExtractedFields(
        property_address="42 Harbour View Drive, Surfers Paradise QLD 4217",
        lot_number="42",
        plan_number="SP123456",
        title_type="Torrens",
        purchase_price=1250000.0,
        deposit_amount=156250.0,
        deposit_percentage=12.5,
        settlement_period=42,
        settlement_date=datetime(2026, 4, 18),
        vendor_name="John Smith",
        purchaser_name="Jane Doe",
        zoning="Residential",
        easements=[
            {
                "type": "Drainage",
                "description": "Sydney Water drainage easement affecting rear of property",
                "beneficiary": "Sydney Water Corporation",
            }
        ],
        restrictive_covenants=[],
        caveats=[],
        bushfire_risk=False,
        flood_risk=False,
        heritage_restriction=False,
        strata_scheme=False,
        special_conditions=[
            {
                "number": "1",
                "title": "Pool Equipment Compliance",
                "summary": "Pool equipment must comply with current safety standards within 14 days",
                "risk_level": "medium",
            },
            {
                "number": "2",
                "title": "Settlement Adjustment",
                "summary": "Rental adjustment to be made at settlement",
                "risk_level": "low",
            },
        ],
        confidence_score=0.92,
    )
    
    # Create sample risks
    risks = [
        DetectedRisk(
            id="risk_1",
            category=RiskCategory.SETTLEMENT,
            severity=RiskSeverity.MEDIUM,
            title="Short Settlement Period",
            description="The contract specifies a 42-day settlement period, which is shorter than the typical 60-90 day period.",
            clause_reference="Clause 2.1",
            recommendation="Contact your lender immediately to confirm they can meet this timeline. Consider requesting an extension if needed.",
            plain_english="You have less time than usual to arrange finance and prepare for settlement.",
            confidence=0.95,
            legal_implications=["Finance approval risk", "Time pressure for due diligence"],
        ),
        DetectedRisk(
            id="risk_2",
            category=RiskCategory.EASEMENT,
            severity=RiskSeverity.MEDIUM,
            title="Drainage Easement on Property",
            description="Sydney Water has a drainage easement affecting the rear portion of the property.",
            clause_reference="Schedule 2",
            recommendation="Review the exact location and extent of the easement. No structures can be built over it.",
            plain_english="Sydney Water can access part of your land for drainage maintenance.",
            confidence=0.90,
            legal_implications=["Building restrictions", "Access rights for Sydney Water"],
        ),
        DetectedRisk(
            id="risk_3",
            category=RiskCategory.SPECIAL_CONDITION,
            severity=RiskSeverity.MEDIUM,
            title="Above-Standard Deposit Requirement",
            description="The deposit of 12.5% is higher than the standard 10%.",
            clause_reference="Clause 1.3",
            recommendation="Ensure you have sufficient funds available. Consider negotiating to 10%.",
            plain_english="You need to pay more deposit upfront than usual.",
            confidence=0.95,
            legal_implications=["Higher upfront capital requirement"],
        ),
        DetectedRisk(
            id="risk_4",
            category=RiskCategory.SPECIAL_CONDITION,
            severity=RiskSeverity.LOW,
            title="Pool Compliance Condition",
            description="Special condition requiring pool equipment compliance within 14 days.",
            clause_reference="Special Condition 1",
            recommendation="Arrange pool inspection before exchange to identify any required upgrades.",
            plain_english="The pool must meet safety standards shortly after purchase.",
            confidence=0.88,
            legal_implications=["Potential compliance costs"],
        ),
    ]
    
    # Calculate risk score
    scorer = RiskScorer()
    score = scorer.calculate(risks, fields.to_dict())
    
    # Generate conveyancer report
    analyzer = ConveyanceAnalyzer()
    report = await analyzer.generate_report(
        extracted_fields=fields,
        detected_risks=risks,
        risk_score=score,
    )
    
    # Print the report
    print(report.to_text())
    
    # Also show JSON format
    print("\n\n" + "=" * 60)
    print("JSON FORMAT (for API response):")
    print("=" * 60)
    import json
    print(json.dumps(report.to_dict(), indent=2, default=str))


if __name__ == "__main__":
    asyncio.run(demo_with_sample_data())
