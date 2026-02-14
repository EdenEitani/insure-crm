from sqlalchemy import Column, Text, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector
from ..database import Base
from .base import UUIDMixin


class ContractChunk(Base, UUIDMixin):
    """Contract text chunks for vector search"""

    __tablename__ = "contract_chunks"

    contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="CASCADE"), nullable=False)
    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    page_number = Column(Integer, nullable=True)
    embedding = Column(Vector(1536), nullable=True)  # OpenAI text-embedding-3-small dimension
    created_at = Column(Integer, nullable=False)  # Unix timestamp

    # Relationships
    contract = relationship("Contract", back_populates="contract_chunks")

    def __repr__(self):
        return f"<ContractChunk {self.contract_id} - page {self.page_number}>"
