from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..database import get_db
from ..schemas.auth import SignupRequest, LoginRequest, TokenResponse
from ..services.auth_service import create_agency_with_owner, authenticate_user

router = APIRouter()


@router.post("/signup", response_model=TokenResponse, status_code=201)
async def signup(
    signup_data: SignupRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Create a new agency with an owner user

    - Creates the agency
    - Creates the owner user
    - Returns JWT access token
    """
    ip_address = request.client.host if request.client else None

    agency, user, access_token = create_agency_with_owner(
        db=db,
        agency_name=signup_data.agency_name,
        owner_name=signup_data.full_name,
        owner_email=signup_data.email,
        owner_password=signup_data.password,
        subdomain=signup_data.subdomain,
        ip_address=ip_address
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        agency_id=agency.id,
        role=user.role,
        full_name=user.full_name
    )


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db)
):
    """
    Login with email and password

    - Validates credentials
    - Returns JWT access token
    """
    ip_address = request.client.host if request.client else None

    user, access_token = authenticate_user(
        db=db,
        email=login_data.email,
        password=login_data.password,
        ip_address=ip_address
    )

    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user_id=user.id,
        agency_id=user.agency_id,
        role=user.role,
        full_name=user.full_name
    )
