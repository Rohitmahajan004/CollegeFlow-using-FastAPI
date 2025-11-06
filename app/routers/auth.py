# app/routers/auth.py
from datetime import timedelta
from typing import Dict

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.user import User, UserRole
from app.schemas.user_schema import UserCreate, UserOut, Token
from app.core import security
from app.core.security import get_password_hash, verify_password, create_access_token, get_db

router = APIRouter(prefix="/auth", tags=["auth"])

# Dependency injection for DB session (re-usable)
def get_db_dep():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(user_in: UserCreate, db: Session = Depends(get_db_dep)):
    # Prevent duplicate username or email
    existing = db.query(User).filter((User.username == user_in.username) | (User.email == user_in.email)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username or email already exists")

    hashed = get_password_hash(user_in.password)
    user = User(
        username=user_in.username,
        email=user_in.email,
        password_hash=hashed,
        role=UserRole(user_in.role.value) if hasattr(UserRole, user_in.role.value) else user_in.role,
        is_active=True
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/token", response_model=Token)
def login_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db_dep)):
    # OAuth2PasswordRequestForm provides username & password fields (we treat username as username or email)
    username_or_email = form_data.username
    password = form_data.password

    user = db.query(User).filter((User.username == username_or_email) | (User.email == username_or_email)).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not verify_password(password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive user")

    # Create token subject as user.id (string)
    access_token = create_access_token(subject=str(user.id), expires_delta=timedelta(hours=24))
    return {"access_token": access_token, "token_type": "bearer"}

@router.get("/me", response_model=UserOut)
def read_current_user(current_user: User = Depends(security.get_current_user)):
    return current_user
