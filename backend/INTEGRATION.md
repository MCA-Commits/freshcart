# Shopping Cart & Checkout Module – Integration Guide

This module implements **Module 3 (Shopping Cart & Checkout)** using **React.js**, **Python FastAPI**, and **SQL (SQLAlchemy)**.

## Running Locally

### Backend (FastAPI + SQL)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

### Frontend (React + Bootstrap)
```powershell
cd frontend
npm install
npm run dev
```

### Automated Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

## Merge / Integration Points
- **Member 1 (Auth & Profile):** Replace `app/routers/integration.py` auth endpoints (`/api/auth/*`) or keep the shared `users` table and JWT `get_current_user` dependency in `app/auth.py`.
- **Member 2 (Products):** Connect `app/models.py` `Product` table (`products`) and replace `/api/products` in `app/routers/integration.py`.
- **Member 4 (Orders):** Connect `app/services/order_service.py` (`create_order_from_checkout`) with the `orders` / `order_items` tables and `/api/orders` endpoints.
