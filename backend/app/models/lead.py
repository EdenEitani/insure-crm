from sqlalchemy import Column, String, Text, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB, ENUM
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin
from .enums import LeadStatus


class Lead(Base, UUIDMixin, TimestampMixin):
    """Lead/Customer model"""

    __tablename__ = "leads"

    agency_id = Column(UUID(as_uuid=True), ForeignKey("agencies.id"), nullable=False)
    created_by_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    assigned_to_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    status = Column(ENUM('new', 'contacted', 'quoted', 'won', 'lost', name='leadstatus', create_type=False), nullable=False, default='new')
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    profile_data = Column(JSONB, default=dict, nullable=False)
    notes = Column(Text, nullable=True)

    # Relationships
    agency = relationship("Agency", back_populates="leads")
    created_by = relationship("User", foreign_keys=[created_by_user_id], back_populates="created_leads")
    assigned_to = relationship("User", foreign_keys=[assigned_to_user_id], back_populates="assigned_leads")
    tasks = relationship("Task", back_populates="lead", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="lead", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_leads_agency_id", "agency_id"),
        Index("idx_leads_status", "agency_id", "status"),
    )

    def __repr__(self):
        return f"<Lead {self.first_name} {self.last_name}>"
