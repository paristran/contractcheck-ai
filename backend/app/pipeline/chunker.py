"""
Step 2: Contract Chunker

Splits contracts into logical sections for analysis.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum
import re
from app.core.logging import get_logger

logger = get_logger(__name__)


class SectionType(str, Enum):
    """Contract section types"""
    PROPERTY_DETAILS = "property_details"
    TITLE_SEARCH = "title_search"
    SPECIAL_CONDITIONS = "special_conditions"
    SETTLEMENT_TERMS = "settlement_terms"
    ATTACHMENTS = "attachments"
    GENERAL_TERMS = "general_terms"
    FINANCIAL_TERMS = "financial_terms"
    DISCLOSURES = "disclosures"
    UNKNOWN = "unknown"


@dataclass
class ContractChunk:
    """A chunk of contract text"""
    id: str
    section_type: SectionType
    title: str
    text: str
    start_char: int
    end_char: int
    page_number: Optional[int] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class ContractChunker:
    """
    Step 2: Chunk contract into logical sections.
    
    Identifies and separates:
    - Property details
    - Title search information
    - Special conditions
    - Settlement terms
    - Attachments/schedules
    """
    
    # Section header patterns for Australian contracts
    SECTION_PATTERNS = {
        SectionType.PROPERTY_DETAILS: [
            r"property\s+description",
            r"property\s+details",
            r"description\s+of\s+property",
            r"the\s+property",
            r"schedule\s+1",
            r"property\s+particulars",
        ],
        SectionType.TITLE_SEARCH: [
            r"title\s+particulars",
            r"title\s+search",
            r"certificate\s+of\s+title",
            r"foliage\s+identifier",
            r"volume\s+and\s+folio",
            r"title\s+reference",
        ],
        SectionType.SPECIAL_CONDITIONS: [
            r"special\s+condition",
            r"additional\s+condition",
            r"special\s+provision",
            r"clause\s+\d+",
            r"condition\s+\d+",
        ],
        SectionType.SETTLEMENT_TERMS: [
            r"settlement",
            r"completion",
            r"settlement\s+date",
            r"settlement\s+period",
            r"completion\s+date",
        ],
        SectionType.FINANCIAL_TERMS: [
            r"purchase\s+price",
            r"deposit",
            r"balance\s+payable",
            r"payment\s+terms",
            r"price\s+and\s+payment",
        ],
        SectionType.DISCLOSURES: [
            r"disclosure",
            r"section\s+32",
            r"vendor\s+statement",
            r"disclosure\s+statement",
        ],
        SectionType.ATTACHMENTS: [
            r"schedule",
            r"annexure",
            r"attachment",
            r"appendix",
            r"exhibit",
        ],
    }
    
    def __init__(
        self,
        chunk_size: int = 1500,
        chunk_overlap: int = 200,
        min_chunk_size: int = 100,
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size
    
    def chunk(self, text: str, pages: List[Dict] = None) -> List[ContractChunk]:
        """
        Split contract text into logical chunks.
        
        Args:
            text: Full contract text
            pages: Optional page information
            
        Returns:
            List of ContractChunk objects
        """
        logger.info("starting_document_chunking", text_length=len(text))
        
        # Step 1: Identify section boundaries
        sections = self._identify_sections(text)
        
        # Step 2: Create chunks from sections
        chunks = []
        chunk_id = 0
        
        for section in sections:
            section_chunks = self._chunk_section(
                section=section,
                chunk_id_start=chunk_id,
                pages=pages,
            )
            chunks.extend(section_chunks)
            chunk_id += len(section_chunks)
        
        logger.info("document_chunked", chunk_count=len(chunks))
        return chunks
    
    def _identify_sections(self, text: str) -> List[Dict[str, Any]]:
        """Identify logical sections in the contract"""
        sections = []
        lines = text.split('\n')
        
        current_section = {
            "type": SectionType.GENERAL_TERMS,
            "title": "General Terms",
            "start": 0,
            "text": "",
        }
        
        for i, line in enumerate(lines):
            # Check if this line is a section header
            detected_type = self._detect_section_type(line)
            
            if detected_type and detected_type != current_section["type"]:
                # Save current section
                if current_section["text"].strip():
                    sections.append({
                        **current_section,
                        "end": i,
                    })
                
                # Start new section
                current_section = {
                    "type": detected_type,
                    "title": self._extract_title(line),
                    "start": i,
                    "text": line + "\n",
                }
            else:
                current_section["text"] += line + "\n"
        
        # Add final section
        if current_section["text"].strip():
            sections.append({
                **current_section,
                "end": len(lines),
            })
        
        return sections
    
    def _detect_section_type(self, line: str) -> Optional[SectionType]:
        """Detect section type from a line"""
        line_lower = line.lower().strip()
        
        # Skip very short lines
        if len(line_lower) < 5:
            return None
        
        for section_type, patterns in self.SECTION_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, line_lower):
                    return section_type
        
        return None
    
    def _extract_title(self, line: str) -> str:
        """Extract clean section title"""
        # Remove common prefixes
        title = re.sub(r'^\d+\.?\s*', '', line.strip())
        title = re.sub(r'^[A-Z]\.\s*', '', title)
        return title[:100]  # Limit length
    
    def _chunk_section(
        self,
        section: Dict[str, Any],
        chunk_id_start: int,
        pages: List[Dict] = None,
    ) -> List[ContractChunk]:
        """Split a section into chunks"""
        text = section["text"]
        
        # If section is small enough, return as single chunk
        if len(text) <= self.chunk_size:
            return [
                ContractChunk(
                    id=f"chunk_{chunk_id_start}",
                    section_type=section["type"],
                    title=section["title"],
                    text=text.strip(),
                    start_char=section["start"],
                    end_char=section["end"],
                    metadata={"section_title": section["title"]},
                )
            ]
        
        # Split large sections into smaller chunks
        chunks = []
        start = 0
        chunk_id = chunk_id_start
        
        while start < len(text):
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for paragraph break
                last_para = text.rfind('\n\n', start, end)
                if last_para > start + self.min_chunk_size:
                    end = last_para
                else:
                    # Look for sentence break
                    last_period = text.rfind('. ', start, end)
                    if last_period > start + self.min_chunk_size:
                        end = last_period + 1
            
            chunk_text = text[start:end].strip()
            
            if len(chunk_text) >= self.min_chunk_size:
                chunks.append(ContractChunk(
                    id=f"chunk_{chunk_id}",
                    section_type=section["type"],
                    title=section["title"],
                    text=chunk_text,
                    start_char=section["start"] + start,
                    end_char=section["start"] + end,
                    metadata={
                        "section_title": section["title"],
                        "chunk_index": chunk_id - chunk_id_start,
                    },
                ))
                chunk_id += 1
            
            start = end - self.chunk_overlap
            
            if start >= len(text):
                break
        
        return chunks


# Singleton instance
contract_chunker = ContractChunker()
