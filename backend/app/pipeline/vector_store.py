"""
Step 4: Vector Store

Stores contract chunks in Supabase Vector for semantic search.
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import asyncio
import numpy as np
from openai import AsyncOpenAI
from sqlalchemy import select, text as sql_text
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.logging import get_logger
from app.models.database import async_session_maker

logger = get_logger(__name__)


@dataclass
class SearchResult:
    """Result from vector search"""
    chunk_id: str
    text: str
    section_type: str
    score: float
    metadata: Dict[str, Any]


class VectorStore:
    """
    Step 4: Store and search contract chunks using vector embeddings.
    
    Uses Supabase Vector (pgvector) for storage and OpenAI embeddings.
    """
    
    def __init__(
        self,
        openai_key: Optional[str] = None,
        embedding_model: str = "text-embedding-3-small",
        embedding_dimensions: int = 1536,
    ):
        self.openai_key = openai_key or settings.OPENAI_API_KEY
        self.embedding_model = embedding_model
        self.embedding_dimensions = embedding_dimensions
        self._openai_client = None
    
    @property
    def openai_client(self) -> AsyncOpenAI:
        if self._openai_client is None:
            self._openai_client = AsyncOpenAI(api_key=self.openai_key)
        return self._openai_client
    
    async def create_embedding(self, text: str) -> List[float]:
        """Create embedding for a single text"""
        response = await self.openai_client.embeddings.create(
            model=self.embedding_model,
            input=text,
        )
        return response.data[0].embedding
    
    async def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for multiple texts (batch)"""
        # Batch in groups of 100
        batch_size = 100
        all_embeddings = []
        
        for i in range(0, len(texts), batch_size):
            batch = texts[i:i + batch_size]
            response = await self.openai_client.embeddings.create(
                model=self.embedding_model,
                input=batch,
            )
            batch_embeddings = [item.embedding for item in response.data]
            all_embeddings.extend(batch_embeddings)
        
        return all_embeddings
    
    async def store_chunks(
        self,
        contract_id: str,
        chunks: List[Any],  # List of ContractChunk
    ) -> int:
        """
        Store chunks with embeddings in database.
        
        Args:
            contract_id: Contract UUID
            chunks: List of ContractChunk objects
            
        Returns:
            Number of chunks stored
        """
        logger.info("storing_chunks", contract_id=contract_id, chunk_count=len(chunks))
        
        # Create embeddings for all chunks
        texts = [chunk.text for chunk in chunks]
        embeddings = await self.create_embeddings(texts)
        
        # Store in database
        async with async_session_maker() as session:
            for chunk, embedding in zip(chunks, embeddings):
                # Insert into contract_embeddings table
                await session.execute(
                    sql_text("""
                        INSERT INTO contract_embeddings 
                        (contract_id, chunk_id, chunk_index, chunk_text, embedding, metadata)
                        VALUES (:contract_id, :chunk_id, :chunk_index, :chunk_text, :embedding, :metadata)
                    """),
                    {
                        "contract_id": contract_id,
                        "chunk_id": chunk.id,
                        "chunk_index": chunk.metadata.get("chunk_index", 0),
                        "chunk_text": chunk.text,
                        "embedding": f"[{','.join(map(str, embedding))}]",
                        "metadata": {
                            "section_type": chunk.section_type.value if hasattr(chunk.section_type, 'value') else str(chunk.section_type),
                            "title": chunk.title,
                            "start_char": chunk.start_char,
                            "end_char": chunk.end_char,
                        },
                    }
                )
            
            await session.commit()
        
        logger.info("chunks_stored", contract_id=contract_id, count=len(chunks))
        return len(chunks)
    
    async def search(
        self,
        query: str,
        contract_id: Optional[str] = None,
        limit: int = 5,
        threshold: float = 0.7,
    ) -> List[SearchResult]:
        """
        Search for similar chunks using semantic search.
        
        Args:
            query: Search query
            contract_id: Optional contract to search within
            limit: Maximum results to return
            threshold: Minimum similarity score
            
        Returns:
            List of SearchResult objects
        """
        # Create query embedding
        query_embedding = await self.create_embedding(query)
        
        async with async_session_maker() as session:
            # Build query
            if contract_id:
                sql = sql_text("""
                    SELECT 
                        chunk_id,
                        chunk_text,
                        metadata->>'section_type' as section_type,
                        1 - (embedding <=> :query_embedding) as score,
                        metadata
                    FROM contract_embeddings
                    WHERE contract_id = :contract_id
                    ORDER BY embedding <=> :query_embedding
                    LIMIT :limit
                """)
                params = {
                    "contract_id": contract_id,
                    "query_embedding": f"[{','.join(map(str, query_embedding))}]",
                    "limit": limit,
                }
            else:
                sql = sql_text("""
                    SELECT 
                        chunk_id,
                        chunk_text,
                        metadata->>'section_type' as section_type,
                        1 - (embedding <=> :query_embedding) as score,
                        metadata
                    FROM contract_embeddings
                    ORDER BY embedding <=> :query_embedding
                    LIMIT :limit
                """)
                params = {
                    "query_embedding": f"[{','.join(map(str, query_embedding))}]",
                    "limit": limit,
                }
            
            result = await session.execute(sql, params)
            rows = result.fetchall()
            
            # Convert to SearchResult objects
            results = []
            for row in rows:
                score = float(row.score) if row.score else 0.0
                if score >= threshold:
                    results.append(SearchResult(
                        chunk_id=row.chunk_id,
                        text=row.chunk_text,
                        section_type=row.section_type or "unknown",
                        score=score,
                        metadata=row.metadata or {},
                    ))
            
            return results
    
    async def delete_contract_chunks(self, contract_id: str) -> int:
        """Delete all chunks for a contract"""
        async with async_session_maker() as session:
            result = await session.execute(
                sql_text("""
                    DELETE FROM contract_embeddings
                    WHERE contract_id = :contract_id
                """),
                {"contract_id": contract_id}
            )
            await session.commit()
            return result.rowcount
    
    async def find_similar_contracts(
        self,
        contract_id: str,
        limit: int = 5,
    ) -> List[Dict[str, Any]]:
        """Find similar contracts based on content"""
        async with async_session_maker() as session:
            # Get average embedding for contract
            avg_result = await session.execute(
                sql_text("""
                    SELECT AVG(embedding) as avg_embedding
                    FROM contract_embeddings
                    WHERE contract_id = :contract_id
                """),
                {"contract_id": contract_id}
            )
            avg_row = avg_result.fetchone()
            
            if not avg_row or not avg_row.avg_embedding:
                return []
            
            # Find similar contracts
            result = await session.execute(
                sql_text("""
                    SELECT 
                        contract_id,
                        AVG(1 - (embedding <=> :avg_embedding)) as similarity
                    FROM contract_embeddings
                    WHERE contract_id != :contract_id
                    GROUP BY contract_id
                    ORDER BY similarity DESC
                    LIMIT :limit
                """),
                {
                    "contract_id": contract_id,
                    "avg_embedding": str(avg_row.avg_embedding),
                    "limit": limit,
                }
            )
            
            return [
                {"contract_id": row.contract_id, "similarity": float(row.similarity)}
                for row in result.fetchall()
            ]


# SQL for creating the table
CREATE_TABLE_SQL = """
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS contract_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    contract_id UUID NOT NULL REFERENCES contracts(id) ON DELETE CASCADE,
    chunk_id VARCHAR(100) NOT NULL,
    chunk_index INTEGER NOT NULL,
    chunk_text TEXT NOT NULL,
    embedding vector(1536),
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_embeddings_contract ON contract_embeddings(contract_id);
CREATE INDEX idx_embeddings_vector ON contract_embeddings 
    USING ivfflat (embedding vector_cosine_ops)
    WITH (lists = 100);
"""

# Singleton instance
vector_store = VectorStore()
