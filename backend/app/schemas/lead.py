from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime
import uuid
from ..models.enums import LeadStatus


class LeadBase(BaseModel):
    """Base lead schema"""
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    notes: Optional[str] = None


class LeadCreate(LeadBase):
    """Create lead request"""
    profile_data: dict = Field(default_factory=dict)
    assigned_to_user_id: Optional[uuid.UUID] = None


class LeadUpdate(BaseModel):
    """Update lead request"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = Field(None, max_length=20)
    status: Optional[LeadStatus] = None
    profile_data: Optional[dict] = None
    notes: Optional[str] = None
    assigned_to_user_id: Optional[uuid.UUID] = None


class LeadResponse(LeadBase):
    """Lead response"""
    id: uuid.UUID
    agency_id: uuid.UUID
    created_by_user_id: uuid.UUID
    assigned_to_user_id: Optional[uuid.UUID]
    status: LeadStatus
    profile_data: dict
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskBase(BaseModel):
    """Base task schema"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None


class TaskCreate(TaskBase):
    """Create task request"""
    assigned_to_user_id: Optional[uuid.UUID] = None


class TaskUpdate(BaseModel):
    """Update task request"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    is_completed: Optional[bool] = None


class TaskResponse(TaskBase):
    """Task response"""
    id: uuid.UUID
    lead_id: uuid.UUID
    assigned_to_user_id: uuid.UUID
    is_completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
