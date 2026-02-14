from sqlalchemy import Column, String, Boolean, ForeignKey, Index
from sqlalchemy.dialects.postgresql import UUID, ENUM
from sqlalchemy.orm import relationship
from ..database import Base
from .base import UUIDMixin, TimestampMixin
from .enums import UserRole


class User(Base, UUIDMixin, TimestampMixin):
    """User model with RBAC"""

    __tablename__ = "users"

    agency_id = Column(UUID(as_uuid=True), ForeignKey("agencies.id"), nullable=False)
    email = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(ENUM('owner', 'admin', 'agent', 'backoffice', name='userrole', create_type=False), nullable=False, default='agent')
    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    agency = relationship("Agency", back_populates="users")
    created_leads = relationship(
        "Lead",
        foreign_keys="Lead.created_by_user_id",
        back_populates="created_by"
    )
    assigned_leads = relationship(
        "Lead",
        foreign_keys="Lead.assigned_to_user_id",
        back_populates="assigned_to"
    )
    assigned_tasks = relationship("Task", back_populates="assigned_to")
    uploaded_contracts = relationship("Contract", back_populates="uploaded_by")
    reviewed_contract_terms = relationship("ContractTerms", back_populates="reviewed_by")
    generated_recommendations = relationship("Recommendation", back_populates="generated_by")

    __table_args__ = (
        Index("idx_users_email", "email", unique=True),
        Index("idx_users_agency_id", "agency_id"),
    )

    def __repr__(self):
        return f"<User {self.email}>"
