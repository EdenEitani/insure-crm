from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date
import uuid


class ContractUpload(BaseModel):
    """Contract upload metadata"""
    insurance_company: str = Field(..., min_length=1, max_length=200)
    product_type: str = Field(..., min_length=1, max_length=200)
    effective_date_start: Optional[date] = None
    effective_date_end: Optional[date] = None
    notes: Optional[str] = None


class ContractResponse(BaseModel):
    """Contract response"""
    id: uuid.UUID
    agency_id: uuid.UUID
    uploaded_by_user_id: uuid.UUID
    insurance_company: str
    product_type: str
    file_name: str
    file_size_bytes: int
    mime_type: str
    version: int
    parent_contract_id: Optional[uuid.UUID]
    effective_date_start: Optional[date]
    effective_date_end: Optional[date]
    notes: Optional[str]
    is_verified: bool
    created_at: datetime
    updated_at: datetime
    download_url: Optional[str] = None

    class Config:
        from_attributes = True


class ContractTermsResponse(BaseModel):
    """Contract terms response"""
    id: uuid.UUID
    contract_id: uuid.UUID
    extracted_data: dict
    confidence_score: Optional[float]
    reviewed_by_user_id: Optional[uuid.UUID]
    reviewed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class ContractTermsUpdate(BaseModel):
    """Update extracted contract terms"""
    extracted_data: dict
