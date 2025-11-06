# app/routers/department.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.database import SessionLocal
from app.models.department import Department
from app.schemas.department_schema import DepartmentCreate, DepartmentUpdate, DepartmentOut
from app.core.security import require_role, get_current_user
from app.utils.redis_cache import get_cache, set_cache, delete_cache

router = APIRouter(prefix="/departments", tags=["departments"])

# Dependency for DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/", response_model=List[DepartmentOut])
def list_departments(db: Session = Depends(get_db)):
    cache_key = "departments_all"
    cached = get_cache(cache_key)
    if cached:
        print("✅ Cache hit — returning from Redis")
        return cached

    departments = db.query(Department).order_by(Department.id).all()
    result = [DepartmentOut.from_orm(dep) for dep in departments]
    set_cache(cache_key, [dep.dict() for dep in result])
    return result

@router.get("/{department_id}", response_model=DepartmentOut)
def get_department(department_id: int, db: Session = Depends(get_db)):
    dep = db.query(Department).filter(Department.id == department_id).first()
    if not dep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    return dep

@router.post("/", response_model=DepartmentOut, status_code=status.HTTP_201_CREATED,
             dependencies=[Depends(require_role("admin"))])
def create_department(department_in: DepartmentCreate, db: Session = Depends(get_db)):
    dep = Department(name=department_in.name, head_id=department_in.head_id)
    db.add(dep)
    db.commit()
    db.refresh(dep)
    delete_cache("departments_all")  # clear cache
    return dep

@router.put("/{department_id}", response_model=DepartmentOut,
            dependencies=[Depends(require_role("admin"))])
def update_department(department_id: int, department_in: DepartmentUpdate, db: Session = Depends(get_db)):
    dep = db.query(Department).filter(Department.id == department_id).first()
    if not dep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    if department_in.name:
        dep.name = department_in.name
    if department_in.head_id is not None:
        dep.head_id = department_in.head_id
    db.commit()
    db.refresh(dep)
    delete_cache("departments_all")
    return dep

@router.delete("/{department_id}", status_code=status.HTTP_204_NO_CONTENT,
               dependencies=[Depends(require_role("admin"))])
def delete_department(department_id: int, db: Session = Depends(get_db)):
    dep = db.query(Department).filter(Department.id == department_id).first()
    if not dep:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Department not found")
    db.delete(dep)
    db.commit()
    delete_cache("departments_all")
    return {"detail": "Department deleted"}
