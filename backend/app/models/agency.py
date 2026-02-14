from sqlalchemy import Column, String, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin


class Agency(Base, UUIDMixin, TimestampMixin):
    """Agency model - tenant root"""

    __tablename__ = "agencies"

    name = Column(String, nullable=False)
    subdomain = Column(String, unique=True, nullable=True)
    settings = Column(JSONB, default=dict, nullable=False)

    # Relationships
    users = relationship("User", back_populates="agency", cascade="all, delete-orphan")
    leads = relationship("Lead", back_populates="agency", cascade="all, delete-orphan")
    contracts = relationship("Contract", back_populates="agency", cascade="all, delete-orphan")
    recommendations = relationship("Recommendation", back_populates="agency", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="agency", cascade="all, delete-orphan")

    __table_args__ = (
        Index("idx_agencies_subdomain", "subdomain", unique=True),
    )

    def __repr__(self):
        return f"<Agency {self.name}>"
