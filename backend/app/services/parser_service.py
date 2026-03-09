"""
Document parsing service using LlamaParse
"""
from typing import Dict, Any, List
from llama_parse import LlamaParse
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)


class ParserService:
    """Service for parsing PDF documents using LlamaParse"""
    
    def __init__(self):
        self.parser = LlamaParse(
            api_key=settings.LLAMAPARSE_API_KEY,
            result_type="text",
            verbose=True,
            language="en",
        )
    
    async def parse_contract(self, file_content: bytes) -> Dict[str, Any]:
        """
        Parse a contract PDF and extract text content.
        Returns parsed text and metadata.
        """
        try:
            # LlamaParse requires a file path, so we need to save temporarily
            import tempfile
            import os
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(file_content)
                tmp_path = tmp_file.name
            
            try:
                # Parse the document
                documents = await self.parser.aload_data(tmp_path)
                
                if not documents:
                    raise ValueError("No content extracted from PDF")
                
                # Combine all document text
                full_text = "\n\n".join(doc.text for doc in documents)
                
                result = {
                    "text": full_text,
                    "page_count": len(documents),
                    "metadata": {
                        "parser": "llamaparse",
                        "char_count": len(full_text),
                    }
                }
                
                logger.info(
                    "contract_parsed",
                    page_count=result["page_count"],
                    char_count=len(full_text),
                )
                
                return result
                
            finally:
                # Clean up temp file
                os.unlink(tmp_path)
                
        except Exception as e:
            logger.error("contract_parsing_failed", error=str(e))
            raise
    
    def chunk_text(
        self,
        text: str,
        chunk_size: int = 1000,
        overlap: int = 200,
    ) -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks for embedding.
        Returns list of chunks with metadata.
        """
        chunks = []
        start = 0
        chunk_index = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # Try to break at sentence or paragraph boundary
            if end < len(text):
                # Look for paragraph break
                last_para = chunk_text.rfind("\n\n")
                if last_para > chunk_size // 2:
                    chunk_text = chunk_text[:last_para]
                    end = start + last_para
                else:
                    # Look for sentence break
                    last_period = chunk_text.rfind(". ")
                    if last_period > chunk_size // 2:
                        chunk_text = chunk_text[:last_period + 1]
                        end = start + last_period + 1
            
            chunks.append({
                "index": chunk_index,
                "text": chunk_text.strip(),
                "start_char": start,
                "end_char": end,
            })
            
            chunk_index += 1
            start = end - overlap
            
            if start >= len(text):
                break
        
        logger.info("text_chunked", chunk_count=len(chunks))
        return chunks


# Singleton instance
parser_service = ParserService()
