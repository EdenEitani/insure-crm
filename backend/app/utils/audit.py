from typing import Optional, Any
from sqlalchemy.orm import Session
from datetime import datetime
import uuid


def log_action(
    db: Session,
    agency_id: uuid.UUID,
    action: str,
    user_id: Optional[uuid.UUID] = None,
    resource_type: Optional[str] = None,
    resource_id: Optional[uuid.UUID] = None,
    changes: Optional[dict[str, Any]] = None,
    ip_address: Optional[str] = None
):
    """
    Log an audit action to the database

    Args:
        db: Database session
        agency_id: Agency ID for tenant isolation
        action: Action type (e.g., "user.login", "contract.upload")
        user_id: User who performed the action
        resource_type: Type of resource affected (e.g., "lead", "contract")
        resource_id: ID of the affected resource
        changes: Before/after values
        ip_address: IP address of the request
    """
    from ..models.audit_log import AuditLog

    audit_log = AuditLog(
        agency_id=agency_id,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        changes=changes,
        ip_address=ip_address
    )
    db.add(audit_log)
    db.commit()
