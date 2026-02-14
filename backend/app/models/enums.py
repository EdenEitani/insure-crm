import enum


class UserRole(str, enum.Enum):
    """User roles for RBAC"""
    OWNER = "owner"
    ADMIN = "admin"
    AGENT = "agent"
    BACKOFFICE = "backoffice"


class LeadStatus(str, enum.Enum):
    """Lead lifecycle status"""
    NEW = "new"
    CONTACTED = "contacted"
    QUOTED = "quoted"
    WON = "won"
    LOST = "lost"
