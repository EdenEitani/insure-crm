from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from typing import Optional
import uuid

from ..models.agency import Agency
from ..models.user import User
from ..utils.security import get_password_hash, verify_password, create_access_token
from ..utils.audit import log_action


def create_agency_with_owner(
    db: Session,
    agency_name: str,
    owner_name: str,
    owner_email: str,
    owner_password: str,
    subdomain: Optional[str] = None,
    ip_address: Optional[str] = None
) -> tuple[Agency, User, str]:
    """
    Create a new agency with an owner user

    Returns:
        tuple: (agency, user, access_token)
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == owner_email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    # Check if subdomain already exists
    if subdomain:
        existing_agency = db.query(Agency).filter(Agency.subdomain == subdomain).first()
        if existing_agency:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subdomain already taken"
            )

    # Create agency
    agency = Agency(
        name=agency_name,
        subdomain=subdomain,
        settings={}
    )
    db.add(agency)
    db.flush()  # Get agency ID

    # Create owner user
    user = User(
        agency_id=agency.id,
        email=owner_email,
        password_hash=get_password_hash(owner_password),
        full_name=owner_name,
        role='owner',
        is_active=True
    )
    db.add(user)
    db.flush()  # Get user ID

    # Create access token
    access_token = create_access_token(data={
        "sub": str(user.id),
        "agency_id": str(agency.id),
        "role": user.role
    })

    # Log the signup
    log_action(
        db=db,
        agency_id=agency.id,
        user_id=user.id,
        action="user.signup",
        resource_type="user",
        resource_id=user.id,
        ip_address=ip_address
    )

    db.commit()
    db.refresh(agency)
    db.refresh(user)

    return agency, user, access_token


def authenticate_user(
    db: Session,
    email: str,
    password: str,
    ip_address: Optional[str] = None
) -> tuple[User, str]:
    """
    Authenticate a user and return user + access token

    Returns:
        tuple: (user, access_token)

    Raises:
        HTTPException: If credentials are invalid
    """
    user = db.query(User).filter(User.email == email).first()

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Create access token
    access_token = create_access_token(data={
        "sub": str(user.id),
        "agency_id": str(user.agency_id),
        "role": user.role
    })

    # Log the login
    log_action(
        db=db,
        agency_id=user.agency_id,
        user_id=user.id,
        action="user.login",
        resource_type="user",
        resource_id=user.id,
        ip_address=ip_address
    )

    return user, access_token
