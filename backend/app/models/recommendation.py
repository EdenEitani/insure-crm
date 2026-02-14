from sqlalchemy import Column, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin


class Recommendation(Base, UUIDMixin, TimestampMixin):
    """Recommendation cache and audit trail"""

    __tablename__ = "recommendations"

    agency_id = Column(UUID(as_uuid=True), ForeignKey("agencies.id"), nullable=False)
    lead_id = Column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), nullable=False)
    generated_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    ranked_products = Column(JSONB, nullable=False)
    lead_profile_snapshot = Column(JSONB, nullable=False)

    # Relationships
    agency = relationship("Agency", back_populates="recommendations")
    lead = relationship("Lead", back_populates="recommendations")
    generated_by = relationship("User", back_populates="generated_recommendations")

    __table_args__ = (
        Index("idx_recommendations_agency_id", "agency_id"),
    )

    def __repr__(self):
        return f"<Recommendation for Lead {self.lead_id}>"
