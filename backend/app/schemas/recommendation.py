from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
import uuid


class RankedProduct(BaseModel):
    """A single ranked product recommendation"""
    rank: int
    contract_id: str
    insurance_company: str
    product_type: str
    score: float
    reasons: List[str]
    evidence: List[Dict[str, Any]]


class RecommendationResponse(BaseModel):
    """Recommendation response"""
    id: uuid.UUID
    lead_id: uuid.UUID
    ranked_products: List[RankedProduct]
    lead_profile_snapshot: dict
    created_at: datetime

    class Config:
        from_attributes = True
