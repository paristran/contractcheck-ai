"""
Example output of the Conveyancer Report

This shows what the final report looks like for a property buyer.
"""

SAMPLE_REPORT = """
============================================================
CONTRACT OF SALE - RISK ANALYSIS REPORT
============================================================

Property: 42 Harbour View Drive, Surfers Paradise QLD 4217
Analysis Date: 07 March 2026

------------------------------------------------------------
RISK SCORE: 38/100 (MEDIUM)
------------------------------------------------------------

KEY RISKS:
• [HIGH] Short Settlement Period: 42-day settlement may require quick finance
• [MEDIUM] Drainage Easement: Sydney Water access required for maintenance
• [MEDIUM] Above-Standard Deposit: 12.5% deposit higher than typical 10%
• [LOW] Pool Compliance Condition: Pool must meet safety standards

HIGH PRIORITY ITEMS:
⚠️  Short Settlement Period - Confirm finance can be approved in 42 days

FINANCIAL TERMS:
• Purchase Price: $1,250,000
• Deposit: $156,250 (12.5%)
• Settlement Period: 42 days
• Settlement Date: 18 April 2026

LEGAL ISSUES:
• Drainage Easement: Sydney Water can access for maintenance
• Pool equipment compliance required within 14 days

ENVIRONMENTAL ISSUES:
• Flood Risk: No
• Bushfire Risk: No
• Heritage: No restrictions identified

EASEMENTS:
• Drainage: Sydney Water drainage easement affecting rear of property

SPECIAL CONDITIONS:
🟡 1. Pool Equipment Compliance
   Pool equipment must comply with current safety standards within 14 days
🟢 2. Settlement Adjustment
   Rental adjustment to be made at settlement

------------------------------------------------------------
PLAIN ENGLISH SUMMARY:
------------------------------------------------------------
This contract for 42 Harbour View Drive is relatively straightforward, 
with a few items requiring your attention before signing.

The 42-day settlement period is shorter than usual, so you'll need to 
move quickly with your finance application. Contact your bank or broker 
immediately to ensure they can approve your loan in time.

There's a drainage easement at the back of the property, which means 
Sydney Water has the right to access that area for maintenance. You 
won't be able to build any permanent structures over this easement.

The deposit is 12.5% ($156,250), which is slightly higher than the 
standard 10%. Make sure you have these funds readily available.

The pool needs to meet safety standards shortly after settlement. 
Consider getting a pool inspection done before you commit to the 
purchase to understand any potential compliance costs.

Overall, this is a reasonable contract with manageable issues. Have 
your conveyancer review these items before proceeding.

RECOMMENDATIONS:
1. Contact your lender immediately about the 42-day settlement timeline
2. Review the exact location of the drainage easement before planning any work
3. Arrange a pool inspection before exchange
4. Ensure you have 12.5% deposit funds available
5. Discuss these findings with your conveyancer

NEXT STEPS:
□ Review this analysis with your conveyancer
□ Verify all extracted information matches the contract
□ Confirm environmental status with council
□ Obtain building and pest inspection
□ Review Section 32 vendor statement
□ Confirm finance pre-approval
□ Prepare for settlement

============================================================
Confidence Score: 92%

Disclaimer: This analysis is AI-generated and does not constitute
legal advice. Always consult a qualified conveyancer before
making property decisions.
============================================================
"""

SAMPLE_JSON_OUTPUT = """
{
  "risk_score": 38,
  "risk_level": "medium",
  "key_risks": [
    "[MEDIUM] Short Settlement Period: 42-day settlement may require quick finance",
    "[MEDIUM] Drainage Easement: Sydney Water access required for maintenance",
    "[MEDIUM] Above-Standard Deposit: 12.5% deposit higher than typical 10%",
    "[LOW] Pool Compliance Condition: Pool must meet safety standards"
  ],
  "high_priority_items": [
    "Short Settlement Period"
  ],
  "financial_terms": {
    "purchase_price": 1250000,
    "deposit_amount": 156250,
    "deposit_percentage": 12.5,
    "settlement_period": 42,
    "settlement_date": "18 April 2026"
  },
  "legal_issues": [
    "Drainage Easement: Sydney Water can access for maintenance"
  ],
  "unusual_clauses": [
    "Special Condition 1: Pool Equipment Compliance"
  ],
  "environmental_issues": {
    "flood_risk": "No",
    "bushfire_risk": "No",
    "heritage_restriction": "No restrictions identified"
  },
  "plain_english_summary": "This contract for 42 Harbour View Drive is relatively straightforward...",
  "recommendations": [
    "Contact your lender immediately about the 42-day settlement timeline",
    "Review the exact location of the drainage easement",
    "Arrange a pool inspection before exchange"
  ],
  "next_steps": [
    "Review this analysis with your conveyancer",
    "Verify all extracted information matches the contract",
    "Confirm finance pre-approval"
  ]
}
"""

if __name__ == "__main__":
    print(SAMPLE_REPORT)
