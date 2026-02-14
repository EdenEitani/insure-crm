from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
import uuid

from ..database import get_db
from ..dependencies import get_current_user, get_tenant_context
from ..models.user import User
from ..models.lead import Lead
from ..models.recommendation import Recommendation
from ..utils.tenant import TenantContext
from ..schemas.recommendation import RecommendationResponse
from ..services.recommendation_engine import recommendation_engine

router = APIRouter()


@router.post("/leads/{lead_id}/recommendations", response_model=RecommendationResponse, status_code=201)
async def generate_recommendations(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """
    Generate product recommendations for a lead

    This analyzes the lead's profile against all verified contracts
    and returns ranked product recommendations with explanations.
    """
    # Verify lead exists and belongs to agency
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agency_id == tenant.agency_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )

    # Generate recommendations
    ranked_products = recommendation_engine.generate_recommendations(
        db=db,
        lead=lead,
        agency_id=tenant.agency_id,
        limit=5
    )

    # Create recommendation record
    recommendation = Recommendation(
        agency_id=tenant.agency_id,
        lead_id=lead_id,
        generated_by_user_id=user.id,
        ranked_products=ranked_products,
        lead_profile_snapshot=lead.profile_data
    )
    db.add(recommendation)
    db.commit()
    db.refresh(recommendation)

    return recommendation


@router.get("/leads/{lead_id}/recommendations", response_model=list[RecommendationResponse])
async def get_recommendations(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """
    Get all recommendations for a lead

    Returns recommendations ordered by creation date (most recent first)
    """
    # Verify lead exists and belongs to agency
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agency_id == tenant.agency_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )

    # Get recommendations
    recommendations = db.query(Recommendation).filter(
        Recommendation.lead_id == lead_id,
        Recommendation.agency_id == tenant.agency_id
    ).order_by(Recommendation.created_at.desc()).all()

    return recommendations
