from sqlalchemy import Column, String, Text, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin


class AuditLog(Base, UUIDMixin, TimestampMixin):
    """Audit log for security and compliance"""

    __tablename__ = "audit_logs"

    agency_id = Column(UUID(as_uuid=True), ForeignKey("agencies.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String, nullable=False)
    resource_type = Column(String, nullable=True)
    resource_id = Column(UUID(as_uuid=True), nullable=True)
    changes = Column(JSONB, nullable=True)
    ip_address = Column(INET, nullable=True)

    # Relationships
    agency = relationship("Agency", back_populates="audit_logs")

    __table_args__ = (
        Index("idx_audit_logs_agency_created", "agency_id", "created_at"),
    )

    def __repr__(self):
        return f"<AuditLog {self.action}>"
