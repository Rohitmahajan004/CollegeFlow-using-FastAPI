# app/main.py
from fastapi import FastAPI
from app.routers import auth  # ensure app/routers/__init__.py exists and imports auth
from app.routers import department  # ✅ new import
from app.routers import staff
from app.routers import student
from app.routers import letter  # ensure this import exists alongside others
from fastapi.staticfiles import StaticFiles
app = FastAPI(title="CampusFlow Backend")

app.include_router(auth.router)
app.include_router(department.router)  # ✅ new router
app.include_router(staff.router)
app.include_router(student.router)
app.include_router(letter.router)

# mount uploads folder so files are available under /uploads/letters/...
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

# simple health endpoint
@app.get("/health")
def health():
    return {"status": "ok"}
