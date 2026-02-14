from sqlalchemy import Column, String, Text, ForeignKey, Integer, BigInteger, Boolean, Date, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin


class Contract(Base, UUIDMixin, TimestampMixin):
    """Contract vault model"""

    __tablename__ = "contracts"

    agency_id = Column(UUID(as_uuid=True), ForeignKey("agencies.id"), nullable=False)
    uploaded_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    insurance_company = Column(String, nullable=False)
    product_type = Column(String, nullable=False)
    file_path = Column(String, nullable=False)  # S3 key
    file_name = Column(String, nullable=False)
    file_size_bytes = Column(BigInteger, nullable=False)
    mime_type = Column(String, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    parent_contract_id = Column(UUID(as_uuid=True), ForeignKey("contracts.id"), nullable=True)
    effective_date_start = Column(Date, nullable=True)
    effective_date_end = Column(Date, nullable=True)
    notes = Column(Text, nullable=True)
    raw_text = Column(Text, nullable=True)  # OCR output
    is_verified = Column(Boolean, default=False, nullable=False)

    # Relationships
    agency = relationship("Agency", back_populates="contracts")
    uploaded_by = relationship("User", back_populates="uploaded_contracts")
    parent_contract = relationship("Contract", remote_side="Contract.id")
    contract_chunks = relationship("ContractChunk", back_populates="contract", cascade="all, delete-orphan")
    contract_terms = relationship("ContractTerms", back_populates="contract", uselist=False, cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_contracts_agency_id", "agency_id"),
    )

    def __repr__(self):
        return f"<Contract {self.insurance_company} - {self.product_type}>"
