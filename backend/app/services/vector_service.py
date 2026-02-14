from openai import OpenAI
from sqlalchemy.orm import Session
from typing import List, Optional
import uuid
import time

from ..config import settings
from ..models.contract_chunk import ContractChunk


class VectorService:
    """Vector embedding and search service"""

    def __init__(self):
        # Use OpenAI for embeddings (can switch to Anthropic when they release embedding API)
        self.client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None
        self.embedding_model = "text-embedding-3-small"
        self.embedding_dimension = 1536

    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[tuple[str, int]]:
        """
        Split text into overlapping chunks

        Args:
            text: Text to chunk
            chunk_size: Target chunk size in characters
            overlap: Overlap between chunks

        Returns:
            List of (chunk_text, page_number) tuples
        """
        chunks = []
        current_page = 1

        # Split by page markers if present
        if "=== Page" in text:
            pages = text.split("=== Page")
            for page_section in pages[1:]:  # Skip first empty split
                try:
                    page_num = int(page_section.split("===")[0].strip())
                    page_text = page_section.split("===", 1)[1].strip()

                    # Further split large pages into smaller chunks
                    for i in range(0, len(page_text), chunk_size - overlap):
                        chunk = page_text[i:i + chunk_size]
                        if chunk.strip():
                            chunks.append((chunk, page_num))
                except (ValueError, IndexError):
                    continue
        else:
            # No page markers, just chunk the text
            for i in range(0, len(text), chunk_size - overlap):
                chunk = text[i:i + chunk_size]
                if chunk.strip():
                    chunks.append((chunk, None))

        return chunks

    def generate_embedding(self, text: str) -> List[float]:
        """
        Generate embedding for text using OpenAI

        Args:
            text: Text to embed

        Returns:
            List of floats representing the embedding
        """
        if not self.client:
            # If no OpenAI key, return zero vector (for development)
            return [0.0] * self.embedding_dimension

        response = self.client.embeddings.create(
            input=text,
            model=self.embedding_model
        )
        return response.data[0].embedding

    def create_contract_chunks(
        self,
        db: Session,
        contract_id: uuid.UUID,
        contract_text: str
    ):
        """
        Create and store contract chunks with embeddings

        Args:
            db: Database session
            contract_id: Contract ID
            contract_text: Raw contract text
        """
        # Delete existing chunks for this contract
        db.query(ContractChunk).filter(ContractChunk.contract_id == contract_id).delete()

        # Chunk the text
        chunks = self.chunk_text(contract_text)

        # Create chunk records with embeddings
        for idx, (chunk_text, page_num) in enumerate(chunks):
            embedding = self.generate_embedding(chunk_text)

            chunk = ContractChunk(
                contract_id=contract_id,
                chunk_index=idx,
                chunk_text=chunk_text,
                page_number=page_num,
                embedding=embedding,
                created_at=int(time.time())
            )
            db.add(chunk)

        db.commit()

    def search_similar_chunks(
        self,
        db: Session,
        query_text: str,
        contract_id: Optional[uuid.UUID] = None,
        limit: int = 5
    ) -> List[ContractChunk]:
        """
        Search for similar contract chunks using vector similarity

        Args:
            db: Database session
            query_text: Search query
            contract_id: Optional contract ID to filter by
            limit: Number of results to return

        Returns:
            List of similar contract chunks
        """
        if not self.client:
            # No embeddings available, return empty
            return []

        # Generate query embedding
        query_embedding = self.generate_embedding(query_text)

        # Build query
        query = db.query(ContractChunk)
        if contract_id:
            query = query.filter(ContractChunk.contract_id == contract_id)

        # Use pgvector cosine distance for similarity search
        # Note: SQLAlchemy with pgvector requires raw SQL for optimal performance
        from sqlalchemy import text

        sql = """
            SELECT * FROM contract_chunks
            WHERE (:contract_id IS NULL OR contract_id = :contract_id)
            ORDER BY embedding <=> :embedding::vector
            LIMIT :limit
        """

        result = db.execute(
            text(sql),
            {
                "contract_id": str(contract_id) if contract_id else None,
                "embedding": str(query_embedding),
                "limit": limit
            }
        )

        chunks = [ContractChunk(**dict(row._mapping)) for row in result]
        return chunks


# Global vector service instance
vector_service = VectorService()
