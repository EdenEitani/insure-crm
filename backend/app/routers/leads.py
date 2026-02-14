from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
import uuid

from ..database import get_db
from ..dependencies import get_current_user, get_tenant_context
from ..models.user import User
from ..models.lead import Lead
from ..models.task import Task
from ..models.enums import LeadStatus
from ..utils.tenant import TenantContext
from ..schemas.lead import (
    LeadCreate, LeadUpdate, LeadResponse,
    TaskCreate, TaskUpdate, TaskResponse
)

router = APIRouter()


@router.post("", response_model=LeadResponse, status_code=201)
async def create_lead(
    lead_data: LeadCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Create a new lead"""
    lead = Lead(
        agency_id=tenant.agency_id,
        created_by_user_id=user.id,
        assigned_to_user_id=lead_data.assigned_to_user_id or user.id,
        first_name=lead_data.first_name,
        last_name=lead_data.last_name,
        email=lead_data.email,
        phone=lead_data.phone,
        profile_data=lead_data.profile_data,
        notes=lead_data.notes,
        status='new'
    )
    db.add(lead)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("", response_model=list[LeadResponse])
async def list_leads(
    status: Optional[LeadStatus] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """List leads with optional filtering"""
    query = db.query(Lead).filter(Lead.agency_id == tenant.agency_id)

    if status:
        query = query.filter(Lead.status == status)

    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            (Lead.first_name.ilike(search_pattern)) |
            (Lead.last_name.ilike(search_pattern)) |
            (Lead.email.ilike(search_pattern)) |
            (Lead.phone.ilike(search_pattern))
        )

    query = query.order_by(Lead.created_at.desc())
    leads = query.offset(skip).limit(limit).all()
    return leads


@router.get("/{lead_id}", response_model=LeadResponse)
async def get_lead(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Get a single lead by ID"""
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agency_id == tenant.agency_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )

    return lead


@router.patch("/{lead_id}", response_model=LeadResponse)
async def update_lead(
    lead_id: uuid.UUID,
    lead_data: LeadUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Update a lead"""
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agency_id == tenant.agency_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )

    # Update fields
    update_data = lead_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(lead, field, value)

    db.commit()
    db.refresh(lead)
    return lead


@router.delete("/{lead_id}", status_code=204)
async def delete_lead(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Delete a lead"""
    lead = db.query(Lead).filter(
        Lead.id == lead_id,
        Lead.agency_id == tenant.agency_id
    ).first()

    if not lead:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lead not found"
        )

    db.delete(lead)
    db.commit()
    return None


# Task endpoints
@router.post("/{lead_id}/tasks", response_model=TaskResponse, status_code=201)
async def create_task(
    lead_id: uuid.UUID,
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Create a task for a lead"""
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

    task = Task(
        agency_id=tenant.agency_id,
        lead_id=lead_id,
        assigned_to_user_id=task_data.assigned_to_user_id or user.id,
        title=task_data.title,
        description=task_data.description,
        due_date=task_data.due_date
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@router.get("/{lead_id}/tasks", response_model=list[TaskResponse])
async def list_tasks(
    lead_id: uuid.UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """List tasks for a lead"""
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

    tasks = db.query(Task).filter(
        Task.lead_id == lead_id,
        Task.agency_id == tenant.agency_id
    ).order_by(Task.due_date.asc().nullslast(), Task.created_at.desc()).all()

    return tasks


@router.patch("/tasks/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: uuid.UUID,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
    tenant: TenantContext = Depends(get_tenant_context)
):
    """Update a task"""
    task = db.query(Task).filter(
        Task.id == task_id,
        Task.agency_id == tenant.agency_id
    ).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    # Update fields
    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)
    return task
