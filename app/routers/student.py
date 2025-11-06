# app/routers/student.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import SessionLocal
from app.models.student import Student
from app.models.department import Department
from app.models.user import User
from app.schemas.student_schema import StudentCreate, StudentUpdate, StudentOut
from app.core.security import get_current_user, require_role

router = APIRouter(prefix="/students", tags=["students"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ✅ CREATE student (Admin only)
@router.post("/", response_model=StudentOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_role("admin"))])
def create_student(student_in: StudentCreate, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == student_in.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    dept = db.query(Department).filter(Department.id == student_in.department_id).first()
    if not dept:
        raise HTTPException(status_code=404, detail="Department not found")

    student = Student(**student_in.dict())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


# ✅ GET all students (Admin & Staff)
@router.get("/", response_model=List[StudentOut])
def list_students(db: Session = Depends(get_db), current_user=Depends(get_current_user)):
    if str(current_user.role).lower() == "student":
        raise HTTPException(status_code=403, detail="Students cannot view all records")
    students = db.query(Student).order_by(Student.id).all()
    return students


# ✅ GET student by ID
@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


# ✅ UPDATE student (Admin only)
@router.put("/{student_id}", response_model=StudentOut,
            dependencies=[Depends(require_role("admin"))])
def update_student(student_id: int, student_in: StudentUpdate, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    for key, value in student_in.dict(exclude_unset=True).items():
        setattr(student, key, value)
    db.commit()
    db.refresh(student)
    return student


# ✅ DELETE student (Admin only)
@router.delete("/{student_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_role("admin"))])
def delete_student(student_id: int, db: Session = Depends(get_db)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    db.delete(student)
    db.commit()
    return
