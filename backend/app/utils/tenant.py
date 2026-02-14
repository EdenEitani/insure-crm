from typing import Optional
import uuid


class TenantContext:
    """Context manager for tenant-scoped operations"""

    def __init__(self, agency_id: uuid.UUID, user_id: Optional[uuid.UUID] = None):
        self.agency_id = agency_id
        self.user_id = user_id

    def filter_query(self, query):
        """Add agency_id filter to a SQLAlchemy query"""
        return query.filter_by(agency_id=self.agency_id)
