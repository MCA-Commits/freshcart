# Module 5: Admin Dashboard & Customer Management

Owner: Divyaashree · Branch: `feature/admin-dashboard` · FastAPI + SQLAlchemy + React

## What is covered

| Requirement | Where it is |
|---|---|
| Admin dashboard UI | `frontend/src/admin/AdminDashboard.jsx` |
| Total customers and orders overview | Overview tab |
| Sales analytics and charts | Overview tab (daily sales, top products, order status) |
| Customer list and details | Customers tab; click a name |
| Customer monitoring | Active / Inactive / Never ordered filter |
| Daily, weekly and monthly reports | Reports tab, with CSV download |

Rules used (say these in your viva or demo):
- Sales and order counts leave out cancelled orders. Sales includes orders not yet delivered.
- Active = ordered in the last 30 days. Inactive = older orders only.
- Weeks start on Monday. Days follow India time; the database stores UTC.
- This module only reads data. It never changes other members' tables.

## Step 1: Install

Needs Python 3.10+, Node.js 22.12+ and Git. Unzip, open the folder in VS Code, open a terminal.

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

If PowerShell blocks `activate`, use a "Command Prompt" terminal in VS Code instead.

## Step 2: Test the backend

```powershell
python -m pytest -q             # expected: 9 passed
```

## Step 3: Create demo data and a test login

```powershell
python -m admin_dashboard.seed        # fake customers and orders, local SQLite only
python -m admin_dashboard.dev_token   # admin token, valid 12 hours
```

## Step 4: Run the backend

```powershell
python -m uvicorn admin_dashboard.main:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Step 5: Run the frontend (second terminal)

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. If you see "Invalid or expired token", run Step 3's
`dev_token` command again and restart `npm run dev`.

## Step 6: Push to your branch

```bash
# inside the team's FreshCart repository
git checkout main
git pull origin main
git checkout -b feature/admin-dashboard
```

Copy this module's files into the repo, following its existing folders (or add them as
one `admin-module/` folder, including `.gitignore`). Then:

```bash
git status                      # check: no .env.local, .dev_secret, .db or node_modules
git add admin-module            # or the exact folders you copied into
git commit -m "Add admin dashboard and customer management module"
git push -u origin feature/admin-dashboard
```

Then open a Pull Request to `main` on GitHub and tell the team.

## Step 7: Integrate with the team

**Ask each owner to confirm these.** The names below are assumptions; edit
`backend/admin_dashboard/tables.py` if theirs differ.

| Ask | Needed |
|---|---|
| Member 1 | `users(id, name, email, phone, role, created_at)`; roles `customer` / `admin` |
| Member 1 | Login JWT: HS256, shared `JWT_SECRET`, claims `sub` (as a **string**), `role`, `exp`; saved in `localStorage` as `token` |
| Members 2, 6 | `products(id, name)` |
| Member 4 | `orders(id, user_id, status, total_amount, created_at)` with UTC time and status `cancelled` |
| Member 4 | `order_items(id, order_id, product_id, quantity, unit_price)` |

Backend, in the team's FastAPI app:

```python
from admin_dashboard.router import router as admin_router
app.include_router(admin_router)
```

- Set `DATABASE_URL` and `JWT_SECRET` to the team's values. Never commit the secret.
- A MySQL or PostgreSQL database also needs its Python driver.
- If the team has a shared `get_db`, use it in `router.py` (normal, not async, SQLAlchemy).

Frontend: copy `src/admin/` and render `<AdminDashboard />` on an `/admin` route.
Its CSS is limited to `.adm`, so it does not restyle other pages. When the team design
is final, change the colour variables at the top of `admin.css`
(there is a light and a dark set).

## API

All need an admin token. Base path `/api/admin`.

| GET | Returns |
|---|---|
| `/dashboard?days=30` | everything on the Overview page (7 to 90 days) |
| `/overview` | totals and today's figures |
| `/order-status` | orders per status |
| `/top-products?limit=5` | best sellers |
| `/customers?search=&activity=all&page=1&size=10` | customer list |
| `/customers/{id}` | details and last 10 orders |
| `/reports?period=daily&from=&to=` | report rows and totals |
| `/reports/export` | same as CSV |
