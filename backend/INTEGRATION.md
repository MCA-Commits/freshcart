# Shopping Cart & Checkout Module – Integration Guide

This module implements **Module 3 (Shopping Cart & Checkout)** using **React.js**, **Python FastAPI**, and **SQL (SQLAlchemy)**. The Product Catalogue & Search module uses the same FastAPI app with a separate MongoDB collection.

## Running Locally

### Backend (FastAPI + SQL)
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m app.product_seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

Set `MONGODB_URI`, `MONGODB_DATABASE`, and `MONGODB_COLLECTION` in `.env` before seeding catalogue products.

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
- **Member 2 (Products):** Catalogue CRUD/search uses `/api/catalogue/products` backed by MongoDB. Keep `/api/products` in `app/routers/integration.py` for the existing home/cart integration and its integer product IDs.
- **Member 4 (Orders):** Connect `app/services/order_service.py` (`create_order_from_checkout`) with the `orders` / `order_items` tables and `/api/orders` endpoints.
