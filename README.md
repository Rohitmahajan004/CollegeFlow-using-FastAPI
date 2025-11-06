# 📚 CampusFlow Backend (FastAPI + PostgreSQL + Redis)

A full-featured university correspondence management backend built with **FastAPI**, **SQLAlchemy**, and **PostgreSQL**.

---

## 🚀 Features
- JWT Authentication (Admin / Staff / Student roles)
- Department, Staff, and Student management
- Letter system (with file upload + background tasks)
- Redis caching
- Alembic migrations
- Ready for React frontend integration

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repo
```bash
git clone https://github.com/<your-username>/campusflow-backend.git
cd campusflow-backend

python -m venv venv
source venv/bin/activate        # (Linux/Mac)
venv\Scripts\activate           # (Windows)


pip install -r requirements.txt


Set up environment variables

Create .env file from the example:

cp .env.example .env

Run Alembic migrations
alembic upgrade head


Basic Command — Run Redis in a Container
docker run -d --name redis -p 6379:6379 redis


Start FastAPI server
uvicorn app.main:app --reload

