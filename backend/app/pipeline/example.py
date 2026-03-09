"""
Example: Contract Analysis Pipeline Demo

This script demonstrates the complete 7-step pipeline.
"""
import asyncio
from app.pipeline import ContractPipeline


async def main():
    """Run the pipeline on a sample contract"""
    
    # Initialize pipeline
    pipeline = ContractPipeline(
        store_vectors=False,  # Skip vector storage for demo
        generate_explanations=True,
    )
    
    # Check health
    print("Checking pipeline health...")
    health = await pipeline.health_check()
    for component, status in health.items():
        icon = "✓" if status else "✗"
        print(f"  {icon} {component}")
    
    # Read sample contract
    print("\nReading sample contract...")
    with open("sample_contract.pdf", "rb") as f:
        pdf_content = f.read()
    
    # Process contract
    print("\nProcessing contract through 7-step pipeline...")
    
    async def progress_callback(step: str, progress: int):
        print(f"  [{progress:3d}%] {step}...")
    
    result = await pipeline.process(
        pdf_content=pdf_content,
        contract_id="demo_contract_001",
        progress_callback=progress_callback,
    )
    
    # Display results
    if result.success:
        print(f"\n✓ Analysis Complete!")
        print(f"  Processing time: {result.processing_time_seconds:.2f}s")
        print(f"\n📋 Extracted Information:")
        if result.extracted_fields:
            print(f"  Property: {result.extracted_fields.property_address}")
            print(f"  Price: ${result.extracted_fields.purchase_price:,.0f}")
            print(f"  Settlement: {result.extracted_fields.settlement_period} days")
        
        print(f"\n⚠️  Risks Detected: {len(result.detected_risks)}")
        for risk in result.detected_risks[:5]:
            print(f"  [{risk.severity.value.upper()}] {risk.title}")
        
        print(f"\n📊 Risk Score: {result.risk_score.final_score}/100")
        print(f"  Level: {result.risk_score.risk_level.upper()}")
        
        if result.summary:
            print(f"\n📝 Summary:")
            print(f"  {result.summary}")
    else:
        print(f"\n✗ Analysis Failed")
        print(f"  Step: {result.error_step}")
        print(f"  Error: {result.error_message}")


if __name__ == "__main__":
    asyncio.run(main())
