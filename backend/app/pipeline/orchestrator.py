"""
Contract Pipeline Orchestrator

Coordinates all 7 steps of the document processing pipeline
plus conveyancer-style report generation.
"""
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
import time
from app.core.logging import get_logger
from app.pipeline.parser import DocumentParser, ParsedDocument
from app.pipeline.chunker import ContractChunker, ContractChunk
from app.pipeline.extractor import FieldExtractor, ExtractedFields
from app.pipeline.vector_store import VectorStore
from app.pipeline.risk_detector import RiskDetector, DetectedRisk
from app.pipeline.explainer import PlainEnglishExplainer, PlainEnglishExplanation
from app.pipeline.scorer import RiskScorer, RiskScoreBreakdown
from app.pipeline.conveyancer_report import ConveyanceAnalyzer, ConveyancerReport

logger = get_logger(__name__)


@dataclass
class PipelineResult:
    """Complete result from the pipeline"""
    # Processing status
    success: bool
    processing_time_seconds: float
    
    # Step results
    parsed_document: Optional[ParsedDocument] = None
    chunks: List[ContractChunk] = field(default_factory=list)
    extracted_fields: Optional[ExtractedFields] = None
    detected_risks: List[DetectedRisk] = field(default_factory=list)
    risk_score: Optional[RiskScoreBreakdown] = None
    summary: Optional[str] = None
    conveyancer_report: Optional[ConveyancerReport] = None  # NEW
    
    # Error info
    error_step: Optional[str] = None
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for API response"""
        return {
            "success": self.success,
            "processing_time_seconds": self.processing_time_seconds,
            "extracted_fields": self.extracted_fields.to_dict() if self.extracted_fields else None,
            "risks": [r.to_dict() for r in self.detected_risks],
            "risk_score": {
                "score": self.risk_score.final_score if self.risk_score else 0,
                "level": self.risk_score.risk_level if self.risk_score else "unknown",
                "explanation": self.risk_score.explanation if self.risk_score else "",
                "breakdown": {
                    "risk_adjustments": self.risk_score.risk_adjustments if self.risk_score else {},
                    "bonus_adjustments": self.risk_score.bonus_adjustments if self.risk_score else {},
                },
            },
            "summary": self.summary,
            "conveyancer_report": self.conveyancer_report.to_dict() if self.conveyancer_report else None,
            "metadata": {
                "chunk_count": len(self.chunks),
                "page_count": self.parsed_document.metadata.get("page_count", 0) if self.parsed_document else 0,
                "risk_count": len(self.detected_risks),
                "confidence": self.extracted_fields.confidence_score if self.extracted_fields else 0,
            },
            "error": {
                "step": self.error_step,
                "message": self.error_message,
            } if not self.success else None,
        }


class ContractPipeline:
    """
    Orchestrates the complete 7-step document processing pipeline.
    
    Steps:
    1. Parse PDF with LlamaParse
    2. Chunk document into sections
    3. Extract structured fields with LLM
    4. Store chunks in vector database
    5. Run risk detection
    6. Generate plain English explanations
    7. Calculate risk score
    
    Usage:
        pipeline = ContractPipeline()
        result = await pipeline.process(pdf_bytes)
    """
    
    def __init__(
        self,
        store_vectors: bool = True,
        generate_explanations: bool = True,
        generate_conveyancer_report: bool = True,  # NEW
    ):
        self.store_vectors = store_vectors
        self.generate_explanations = generate_explanations
        self.generate_conveyancer_report = generate_conveyancer_report
        
        # Initialize components
        self.parser = DocumentParser()
        self.chunker = ContractChunker()
        self.extractor = FieldExtractor()
        self.vector_store = VectorStore() if store_vectors else None
        self.risk_detector = RiskDetector()
        self.explainer = PlainEnglishExplainer() if generate_explanations else None
        self.scorer = RiskScorer()
        self.conveyancer = ConveyanceAnalyzer() if generate_conveyancer_report else None  # NEW
    
    async def process(
        self,
        pdf_content: bytes,
        contract_id: Optional[str] = None,
        progress_callback: Optional[callable] = None,
    ) -> PipelineResult:
        """
        Process a contract PDF through the complete pipeline.
        
        Args:
            pdf_content: Raw PDF bytes
            contract_id: Optional contract ID for vector storage
            progress_callback: Optional callback(step_name, progress_pct)
            
        Returns:
            PipelineResult with all analysis data
        """
        start_time = time.time()
        result = PipelineResult(
            success=False,
            processing_time_seconds=0,
        )
        
        try:
            # Step 1: Parse PDF (0-15%)
            if progress_callback:
                await progress_callback("parsing", 0)
            
            logger.info("pipeline_step_1_parsing")
            result.parsed_document = await self.parser.parse(pdf_content)
            
            if progress_callback:
                await progress_callback("parsing", 15)
            
            # Step 2: Chunk document (15-25%)
            if progress_callback:
                await progress_callback("chunking", 15)
            
            logger.info("pipeline_step_2_chunking")
            result.chunks = self.chunker.chunk(
                result.parsed_document.text,
                result.parsed_document.pages,
            )
            
            if progress_callback:
                await progress_callback("chunking", 25)
            
            # Step 3: Extract fields (25-45%)
            if progress_callback:
                await progress_callback("extracting", 25)
            
            logger.info("pipeline_step_3_extracting")
            result.extracted_fields = await self.extractor.extract(
                result.parsed_document.text
            )
            
            if progress_callback:
                await progress_callback("extracting", 45)
            
            # Step 4: Store vectors (45-55%)
            if self.store_vectors and contract_id and self.vector_store:
                if progress_callback:
                    await progress_callback("indexing", 45)
                
                logger.info("pipeline_step_4_storing_vectors")
                await self.vector_store.store_chunks(contract_id, result.chunks)
                
                if progress_callback:
                    await progress_callback("indexing", 55)
            
            # Step 5: Detect risks (55-80%)
            if progress_callback:
                await progress_callback("analyzing", 55)
            
            logger.info("pipeline_step_5_detecting_risks")
            result.detected_risks = await self.risk_detector.detect_risks(
                result.parsed_document.text,
                result.extracted_fields.to_dict() if result.extracted_fields else {},
            )
            
            if progress_callback:
                await progress_callback("analyzing", 80)
            
            # Step 6: Generate explanations (80-90%)
            if self.generate_explanations and self.explainer:
                if progress_callback:
                    await progress_callback("explaining", 80)
                
                logger.info("pipeline_step_6_generating_explanations")
                # Generate plain English for each risk
                for risk in result.detected_risks:
                    if not risk.plain_english:
                        explanation = await self.explainer.explain(
                            risk.description,
                            risk.clause_reference,
                        )
                        risk.plain_english = explanation.explanation
                
                if progress_callback:
                    await progress_callback("explaining", 90)
            
            # Step 7: Calculate risk score (90-100%)
            if progress_callback:
                await progress_callback("scoring", 90)
            
            logger.info("pipeline_step_7_calculating_score")
            result.risk_score = self.scorer.calculate(
                result.detected_risks,
                result.extracted_fields.to_dict() if result.extracted_fields else {},
            )
            
            # Generate summary
            if self.explainer:
                result.summary = await self.explainer.generate_summary(
                    [r.to_dict() for r in result.detected_risks],
                    result.extracted_fields.to_dict() if result.extracted_fields else {},
                )
            
            # Step 8: Generate Conveyancer Report (NEW)
            if self.generate_conveyancer_report and self.conveyancer:
                if progress_callback:
                    await progress_callback("generating_report", 95)
                
                logger.info("pipeline_step_8_conveyancer_report")
                result.conveyancer_report = await self.conveyancer.generate_report(
                    extracted_fields=result.extracted_fields,
                    detected_risks=result.detected_risks,
                    risk_score=result.risk_score,
                    contract_text=result.parsed_document.text,
                )
            
            if progress_callback:
                await progress_callback("complete", 100)
            
            result.success = True
            logger.info("pipeline_complete", risk_count=len(result.detected_risks))
            
        except Exception as e:
            logger.error("pipeline_failed", error=str(e))
            result.error_message = str(e)
            
            # Determine which step failed
            if result.parsed_document is None:
                result.error_step = "parsing"
            elif not result.chunks:
                result.error_step = "chunking"
            elif result.extracted_fields is None:
                result.error_step = "extraction"
            elif not result.detected_risks and result.extracted_fields:
                result.error_step = "risk_detection"
            elif result.risk_score is None:
                result.error_step = "scoring"
            else:
                result.error_step = "unknown"
        
        result.processing_time_seconds = time.time() - start_time
        
        return result
    
    async def process_section(
        self,
        section_text: str,
        section_type: str,
    ) -> Dict[str, Any]:
        """
        Process a specific section of a contract.
        Useful for re-analysis or targeted review.
        """
        result = {
            "section_type": section_type,
            "extracted_data": {},
            "risks": [],
            "explanations": [],
        }
        
        # Extract fields from section
        extracted = await self.extractor.extract_section(section_text, section_type)
        result["extracted_data"] = extracted
        
        # Detect risks in section
        risks = await self.risk_detector.search_risks(
            f"Find risks in this {section_type} section",
            section_text,
        )
        result["risks"] = [r.to_dict() for r in risks]
        
        # Generate explanations
        if self.explainer:
            for risk in risks:
                explanation = await self.explainer.explain(
                    risk.description,
                    risk.clause_reference,
                )
                result["explanations"].append({
                    "risk_id": risk.id,
                    "explanation": explanation.explanation,
                })
        
        return result
    
    async def quick_analysis(self, pdf_content: bytes) -> Dict[str, Any]:
        """
        Quick analysis - just extraction and scoring.
        Skips vector storage and detailed explanations.
        """
        # Parse
        parsed = await self.parser.parse(pdf_content)
        
        # Extract
        fields = await self.extractor.extract(parsed.text)
        
        # Detect risks (limited)
        risks = await self.risk_detector.detect_risks(parsed.text, fields.to_dict())
        
        # Score
        score = self.scorer.calculate(risks, fields.to_dict())
        
        return {
            "property_address": fields.property_address,
            "purchase_price": fields.purchase_price,
            "risk_score": score.final_score,
            "risk_level": score.risk_level,
            "risk_count": len(risks),
            "top_risks": [r.title for r in risks[:5]],
        }
    
    async def health_check(self) -> Dict[str, bool]:
        """Check health of all pipeline components"""
        checks = {
            "parser": False,
            "extractor": False,
            "risk_detector": False,
            "scorer": True,  # No external dependencies
        }
        
        # Test parser
        try:
            # Just verify client initialization
            _ = self.parser.client
            checks["parser"] = True
        except:
            pass
        
        # Test extractor
        try:
            _ = self.extractor.openai_client
            checks["extractor"] = True
        except:
            pass
        
        # Test risk detector
        try:
            _ = self.risk_detector.claude_client
            checks["risk_detector"] = True
        except:
            pass
        
        # Test vector store
        if self.vector_store:
            try:
                _ = self.vector_store.openai_client
                checks["vector_store"] = True
            except:
                checks["vector_store"] = False
        
        return checks


# Singleton instance
contract_pipeline = ContractPipeline()
