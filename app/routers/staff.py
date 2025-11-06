# app/routers/staff.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import SessionLocal
from app.models.staff import Staff
from app.models.department import Department
from app.models.user import User
from app.schemas.staff_schema import StaffCreate, StaffUpdate, StaffOut
from app.core.security import get_current_user, require_role

router = APIRouter(prefix="/staff", tags=["staff"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ✅ CREATE staff (Admin only)
@router.post("/", response_model=StaffOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_role("admin"))])
def create_staff(staff_in: StaffCreate, db: Session = Depends(get_db)):
    # Validate user
    user = db.query(User).filter(User.id == staff_in.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Validate department
    dept = db.query(Department).filter(Department.id == staff_in.department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")

    staff = Staff(**staff_in.dict())
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


# ✅ GET all staff (Admin & Staff)
@router.get("/", response_model=List[StaffOut])
def list_staff(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if str(current_user.role).lower() == "student":
        raise HTTPException(status_code=403, detail="Students cannot view staff list")
    staffs = db.query(Staff).order_by(Staff.id).all()
    return staffs


# ✅ GET staff by ID
@router.get("/{staff_id}", response_model=StaffOut)
def get_staff(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(Staff).filter(Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    return staff


# ✅ UPDATE staff (Admin only)
@router.put("/{staff_id}", response_model=StaffOut,
            dependencies=[Depends(require_role("admin"))])
def update_staff(staff_id: int, staff_in: StaffUpdate, db: Session = Depends(get_db)):
    staff = db.query(Staff).filter(Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    if staff_in.department_id is not None:
        dept = db.query(Department).filter(Department.id == staff_in.department_id).first()
        if not dept:
            raise HTTPException(status_code=400, detail="Invalid department_id: Department not found")


    for key, value in staff_in.dict(exclude_unset=True).items():
        setattr(staff, key, value)
    db.commit()
    db.refresh(staff)
    return staff


# ✅ DELETE staff (Admin only)
@router.delete("/{staff_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_role("admin"))])
def delete_staff(staff_id: int, db: Session = Depends(get_db)):
    staff = db.query(Staff).filter(Staff.id == staff_id).first()
    if not staff:
        raise HTTPException(status_code=404, detail="Staff not found")
    db.delete(staff)
    db.commit()
    return
