# app/routers/letter.py
import os
import shutil
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.letter import Letter, LetterPriority
from app.models.staff import Staff
from app.models.department import Department
from app.schemas.letter_schema import LetterCreate, LetterOut
from app.core.security import get_current_user  # returns User model
from app.models.user import User  # if needed for info

# Config
UPLOAD_DIR = os.path.join(os.getcwd(), "uploads", "letters")
os.makedirs(UPLOAD_DIR, exist_ok=True)

router = APIRouter(prefix="/letters", tags=["letters"])

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# helper background function (simulate sending email/notification)
def notify_on_letter(letter_id: int):
    # replace with real email logic later
    print(f"[Background Task] Letter {letter_id} created. Send notifications here.")

# CREATE letter (multipart/form-data) - staff or admin
@router.post("/", response_model=LetterOut, status_code=status.HTTP_201_CREATED)
def create_letter(
    background_tasks: BackgroundTasks,
    title: str = Form(...),
    content: str = Form(...),
    receiver_department_id: int = Form(...),
    priority: str = Form("medium"),
    attachment: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Only staff or admin can create letters
    role_value = getattr(current_user.role, "value", str(current_user.role)).lower()
    if role_value not in ("staff", "admin"):
        raise HTTPException(status_code=403, detail="Only staff or admin can create letters")


    # find sender staff record for this user
    sender = db.query(Staff).filter(Staff.user_id == current_user.id).first()
    if not sender:
        if role_value == "admin":
            raise HTTPException(status_code=400, detail="Admin must create a staff profile before sending letters")
        raise HTTPException(status_code=400, detail="Staff profile not found for current user")


    # validate department
    dept = db.query(Department).filter(Department.id == receiver_department_id).first()
    if not dept:
        raise HTTPException(status_code=400, detail="Receiver department not found")

    # validate priority
    try:
        priority_enum = LetterPriority(priority)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid priority. Choose from low, medium, high")

    # handle attachment saving
    saved_filename = None
    if attachment:
        # sanitize + unique filename
        ext = os.path.splitext(attachment.filename)[1]
        unique_name = f"{uuid.uuid4().hex}{ext}"
        dest_path = os.path.join(UPLOAD_DIR, unique_name)
        with open(dest_path, "wb") as buffer:
            shutil.copyfileobj(attachment.file, buffer)
        saved_filename = unique_name

    # create letter
    letter = Letter(
        title=title,
        content=content,
        sender_id=sender.id,
        receiver_department_id=receiver_department_id,
        attachment=saved_filename,
        priority=priority_enum
    )
    db.add(letter)
    db.commit()
    db.refresh(letter)

    # schedule background notification
    background_tasks.add_task(notify_on_letter, letter.id)

    return letter

# LIST letters with paging & filtering
@router.get("/", response_model=List[LetterOut])
def list_letters(
    db: Session = Depends(get_db),
    page: int = 1,
    limit: int = 10,
    priority: Optional[str] = None,
    sender_id: Optional[int] = None,
    receiver_department_id: Optional[int] = None,
):
    q = db.query(Letter).order_by(Letter.created_at.desc())

    if priority:
        try:
            q = q.filter(Letter.priority == LetterPriority(priority))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid priority filter")

    if sender_id:
        q = q.filter(Letter.sender_id == sender_id)
    if receiver_department_id:
        q = q.filter(Letter.receiver_department_id == receiver_department_id)

    offset = (page - 1) * limit
    items = q.offset(offset).limit(limit).all()
    return items

# GET single letter
@router.get("/{letter_id}", response_model=LetterOut)
def get_letter(letter_id: int, db: Session = Depends(get_db)):
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail="Letter not found")
    return letter

# DOWNLOAD attachment by filename (secure only serve known files)
@router.get("/attachment/{filename}")
def download_attachment(filename: str):
    path = os.path.join(UPLOAD_DIR, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="File not found")
    # For production you may want to set proper headers, security checks & range requests
    return FileResponse(path, filename=filename)

# DELETE letter (admin or sender)
@router.delete("/{letter_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_letter(letter_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    letter = db.query(Letter).filter(Letter.id == letter_id).first()
    if not letter:
        raise HTTPException(status_code=404, detail="Letter not found")

    # allow admin or original sender to delete
    sender = db.query(Staff).filter(Staff.id == letter.sender_id).first()
    if sender is None:
        raise HTTPException(status_code=500, detail="Letter sender record missing")

    role = str(getattr(current_user, "role", "")).lower()
    if role != "admin" and sender.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to delete this letter")

    # remove attachment file if exists
    if letter.attachment:
        try:
            os.remove(os.path.join(UPLOAD_DIR, letter.attachment))
        except Exception:
            pass

    db.delete(letter)
    db.commit()
    return
