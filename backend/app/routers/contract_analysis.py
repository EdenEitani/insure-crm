from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status
from sqlalchemy.orm import Session
import uuid
import requests

from ..database import get_db
from ..dependencies import get_current_user, get_tenant_context
from ..models.user import User
from ..models.contract import Contract
from ..models.contract_terms import ContractTerms
from ..utils.tenant import TenantContext
from ..schemas.contract import ContractTermsResponse
from ..services.storage_service import storage_service
from ..services.ocr_service import ocr_service
from ..services.ai_service import ai_service
from ..services.vector_service import vector_service

router = APIRouter()


def analyze_contract_task(
    contract_id: uuid.UUID,
    db_url: str
):
    """
    Background task to analyze a contract

    This runs OCR, AI extraction, and vector chunking
    """
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker

    # Create new DB session for background task
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()

    try:
        # Get contract
        contract = db.query(Contract).filter(Contract.id == contract_id).first()
        if not contract:
            return

        # Download file from storage
        download_url = storage_service.get_download_url(contract.file_path)
        response = requests.get(download_url)
        file_bytes = response.content

        # Run OCR
        raw_text = ocr_service.extract_text(file_bytes, contract.mime_type)

        # Save raw text
        contract.raw_text = raw_text
        db.commit()

        # Extract terms with AI
        result = ai_service.extract_contract_terms(
            contract_text=raw_text,
            insurance_company=contract.insurance_company,
            product_type=contract.product_type
        )

        # Save extracted terms
        terms = ContractTerms(
            contract_id=contract.id,
            extracted_data=result["extracted_data"],
            confidence_score=result["confidence_score"]
        )
        db.add(terms)
        db.commit()

        # Create vector chunks
        vector_service.create_contract_chunks(
            db=db,
            contract_id=contract.id,
            contract_text=raw_text
        )

    except Exception as e:
        print(f"Error analyzing contract: {e}")
    finally:
        db.close()


@router.post("/{contract_id}/analyze", status_code=202)
async def analyze_contract(
    contract_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """
    Trigger AI analysis of a contract

    This endpoint:
    1. Runs OCR to extract text
    2. Uses Claude to extract structured terms
    3. Creates vector chunks for semantic search

    The analysis runs in the background and may take 30-60 seconds.
    """
    # Verify contract exists and belongs to agency
    contract = db.query(Contract).filter(
        Contract.id == contract_id,
        Contract.agency_id == tenant.agency_id
    ).first()

    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found"
        )

    # Get database URL for background task
    from ..config import settings
    db_url = settings.database_url

    # Queue background task
    background_tasks.add_task(
        analyze_contract_task,
        contract_id=contract_id,
        db_url=db_url
    )

    return {
        "status": "accepted",
        "message": "Contract analysis started. This may take 30-60 seconds.",
        "contract_id": str(contract_id)
    }
