from sqlalchemy import Column, Float, ForeignKey, DateTime, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin


class ContractTerms(Base, UUIDMixin, TimestampMixin):
    """Structured AI-extracted contract terms"""

    __tablename__ = "contract_terms"

    contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id", ondelete="CASCADE"), unique=True, nullable=False)
    extracted_data = Column(JSONB, nullable=False)
    confidence_score = Column(Float, nullable=True)
    reviewed_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    reviewed_at = Column(DateTime, nullable=True)

    # Relationships
    contract = relationship("Contract", back_populates="contract_terms")
    reviewed_by = relationship("User", back_populates="reviewed_contract_terms")

    __table_args__ = (
        Index("idx_contract_terms_contract_id", "contract_id", unique=True),
    )

    def __repr__(self):
        return f"<ContractTerms {self.contract_id}>"
