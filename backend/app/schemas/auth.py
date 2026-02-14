from pydantic import BaseModel, EmailStr, Field
from typing import Optional
import uuid
from ..models.enums import UserRole


class SignupRequest(BaseModel):
    """Signup request for creating a new agency and owner user"""
    agency_name: str = Field(..., min_length=2, max_length=100)
    subdomain: Optional[str] = Field(None, min_length=3, max_length=50, pattern="^[a-z0-9-]+$")
    full_name: str = Field(..., min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=100)


class LoginRequest(BaseModel):
    """Login request"""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """JWT token response"""
    access_token: str
    token_type: str = "bearer"
    user_id: uuid.UUID
    agency_id: uuid.UUID
    role: UserRole
    full_name: str


class UserResponse(BaseModel):
    """User response"""
    id: uuid.UUID
    agency_id: uuid.UUID
    email: str
    full_name: str
    role: UserRole
    is_active: bool

    class Config:
        from_attributes = True
