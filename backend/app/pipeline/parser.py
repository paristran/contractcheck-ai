"""
Step 1: Document Parser using LlamaParse

Extracts structured text from Contract of Sale PDFs.
"""
import asyncio
from typing import Dict, Any, List, Optional
from dataclasses import dataclass
from llama_parse import LlamaParse
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


@dataclass
class ParsedDocument:
    """Represents a parsed contract document"""
    text: str
    pages: List[Dict[str, Any]]
    metadata: Dict[str, Any]
    tables: List[Dict[str, Any]]
    raw_response: Optional[Dict] = None


class DocumentParser:
    """
    Step 1: Parse PDF documents using LlamaParse.
    
    Features:
    - Extracts text from PDFs with high accuracy
    - Preserves document structure
    - Handles tables and forms
    - Supports Australian legal documents
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        result_type: str = "markdown",
        language: str = "en",
    ):
        self.api_key = api_key or settings.LLAMAPARSE_API_KEY
        self.result_type = result_type
        self.language = language
        self._client = None
    
    @property
    def client(self) -> LlamaParse:
        """Lazy load LlamaParse client"""
        if self._client is None:
            self._client = LlamaParse(
                api_key=self.api_key,
                result_type=self.result_type,
                verbose=True,
                language=self.language,
                # Premium mode for better accuracy on legal documents
                premium_mode=True,
                # Extract tables
                parse_mode="parse_page_with_agentic",
            )
        return self._client
    
    async def parse(self, file_content: bytes) -> ParsedDocument:
        """
        Parse a PDF document and extract structured text.
        
        Args:
            file_content: Raw PDF file bytes
            
        Returns:
            ParsedDocument with text, pages, and metadata
        """
        import tempfile
        import os
        
        logger.info("starting_document_parsing")
        
        # Write to temp file (LlamaParse requires file path)
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file_content)
            tmp_path = tmp.name
        
        try:
            # Parse document
            documents = await self.client.aload_data(tmp_path)
            
            if not documents:
                raise ValueError("No content extracted from PDF")
            
            # Extract text and structure
            full_text = "\n\n".join(doc.text for doc in documents)
            
            # Process pages
            pages = []
            for i, doc in enumerate(documents):
                pages.append({
                    "page_number": i + 1,
                    "text": doc.text,
                    "metadata": doc.metadata if hasattr(doc, 'metadata') else {},
                })
            
            # Extract tables if available
            tables = await self._extract_tables(tmp_path)
            
            metadata = {
                "page_count": len(documents),
                "char_count": len(full_text),
                "word_count": len(full_text.split()),
                "parser": "llamaparse",
                "has_tables": len(tables) > 0,
            }
            
            logger.info(
                "document_parsed",
                page_count=metadata["page_count"],
                char_count=metadata["char_count"],
            )
            
            return ParsedDocument(
                text=full_text,
                pages=pages,
                metadata=metadata,
                tables=tables,
            )
            
        except Exception as e:
            logger.error("document_parsing_failed", error=str(e))
            raise
        finally:
            # Cleanup temp file
            os.unlink(tmp_path)
    
    async def _extract_tables(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract tables from document"""
        try:
            # Use LlamaParse's table extraction
            tables = await self.client.aload_data(
                file_path,
                parsing_instruction="Extract all tables with their headers and data",
            )
            
            # Parse table structure
            extracted_tables = []
            for doc in tables:
                if "|" in doc.text:  # Markdown table indicator
                    extracted_tables.append({
                        "content": doc.text,
                        "type": "markdown_table",
                    })
            
            return extracted_tables
            
        except Exception as e:
            logger.warning("table_extraction_failed", error=str(e))
            return []
    
    def parse_sync(self, file_content: bytes) -> ParsedDocument:
        """Synchronous wrapper for parse"""
        return asyncio.run(self.parse(file_content))


# Singleton instance
document_parser = DocumentParser()
