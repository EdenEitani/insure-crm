from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query, status
from sqlalchemy.orm import Session
from typing import Optional
import uuid
from datetime import date

from ..database import get_db
from ..dependencies import get_current_user, get_tenant_context
from ..models.user import User
from ..models.contract import Contract
from ..models.contract_terms import ContractTerms
from ..utils.tenant import TenantContext
from ..schemas.contract import ContractResponse, ContractTermsResponse, ContractTermsUpdate
from ..services.storage_service import storage_service

router = APIRouter()


@router.post("", response_model=ContractResponse, status_code=201)
async def upload_contract(
    file: UploadFile = File(...),
    insurance_company: str = Form(...),
    product_type: str = Form(...),
    effective_date_start: Optional[str] = Form(None),
    effective_date_end: Optional[str] = Form(None),
    notes: Optional[str] = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Upload a contract file"""
    # Validate file type
    allowed_types = ["application/pdf", "image/png", "image/jpeg", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type {file.content_type} not allowed. Allowed types: PDF, PNG, JPEG, DOCX"
        )

    # Validate file size (50MB max)
    max_size = 50 * 1024 * 1024  # 50MB
    file.file.seek(0, 2)
    file_size = file.file.tell()
    file.file.seek(0)

    if file_size > max_size:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File size exceeds 50MB limit"
        )

    # Upload to storage
    s3_key, file_size_bytes = storage_service.upload_file(
        file=file.file,
        file_name=file.filename,
        content_type=file.content_type,
        agency_id=tenant.agency_id
    )

    # Parse dates
    eff_start = date.fromisoformat(effective_date_start) if effective_date_start else None
    eff_end = date.fromisoformat(effective_date_end) if effective_date_end else None

    # Create contract record
    contract = Contract(
        agency_id=tenant.agency_id,
        uploaded_by_user_id=user.id,
        insurance_company=insurance_company,
        product_type=product_type,
        file_path=s3_key,
        file_name=file.filename,
        file_size_bytes=file_size_bytes,
        mime_type=file.content_type,
        version=1,
        effective_date_start=eff_start,
        effective_date_end=eff_end,
        notes=notes
    )
    db.add(contract)
    db.commit()
    db.refresh(contract)

    return contract


@router.get("", response_model=list[ContractResponse])
async def list_contracts(
    insurance_company: Optional[str] = None,
    product_type: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """List contracts with optional filtering"""
    query = db.query(Contract).filter(Contract.agency_id == tenant.agency_id)

    if insurance_company:
        query = query.filter(Contract.insurance_company.ilike(f"%{insurance_company}%"))

    if product_type:
        query = query.filter(Contract.product_type.ilike(f"%{product_type}%"))

    query = query.order_by(Contract.created_at.desc())
    contracts = query.offset(skip).limit(limit).all()

    # Add download URLs
    for contract in contracts:
        contract.download_url = storage_service.get_download_url(contract.file_path)

    return contracts


@router.get("/{contract_id}", response_model=ContractResponse)
async def get_contract(
    contract_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Get a single contract by ID"""
    contract = db.query(Contract).filter(
        Contract.id == contract_id,
        Contract.agency_id == tenant.agency_id
    ).first()

    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found"
        )

    # Add download URL
    contract.download_url = storage_service.get_download_url(contract.file_path)

    return contract


@router.get("/{contract_id}/terms", response_model=ContractTermsResponse)
async def get_contract_terms(
    contract_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Get extracted terms for a contract"""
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

    terms = db.query(ContractTerms).filter(
        ContractTerms.contract_id == contract_id
    ).first()

    if not terms:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract terms not yet extracted. Please run analysis first."
        )

    return terms


@router.patch("/{contract_id}/terms", response_model=ContractTermsResponse)
async def update_contract_terms(
    contract_id: uuid.UUID,
    terms_data: ContractTermsUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Update extracted contract terms (manual review)"""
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

    terms = db.query(ContractTerms).filter(
        ContractTerms.contract_id == contract_id
    ).first()

    if not terms:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract terms not found"
        )

    # Update terms
    terms.extracted_data = terms_data.extracted_data
    db.commit()
    db.refresh(terms)

    return terms


@router.post("/{contract_id}/approve", response_model=ContractResponse)
async def approve_contract(
    contract_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Mark contract as verified/approved"""
    contract = db.query(Contract).filter(
        Contract.id == contract_id,
        Contract.agency_id == tenant.agency_id
    ).first()

    if not contract:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Contract not found"
        )

    contract.is_verified = True
    db.commit()
    db.refresh(contract)

    return contract
