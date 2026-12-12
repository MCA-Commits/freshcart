# FreshCart

FreshCart is a collaborative online grocery delivery application. The repository
contains the customer-facing cart and checkout flow, authentication, order
tracking, administration, and inventory modules.

## Application modules

- `frontend/` and `backend/app/`: React cart and checkout UI with a FastAPI and
  SQL backend.
- `backend/server.js`, `backend/routes/`, and `backend/models/`: Express and
  MongoDB order and delivery API.
- `client/`, `server/`, and `validation-service/`: authentication and profile
  module with a Python validation service.
- `freshcart-admin-module/`: administration dashboard.
- `inventory-management/`: product and inventory administration.

The cart/checkout API and order/delivery API are separate services with separate
data stores. The order UI calls the Express API; the cart and checkout UI calls
the FastAPI API.

## Run cart and checkout

Start the FastAPI backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m app.seed
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

From the repository root, install the JavaScript workspaces and start the
frontend:

```powershell
npm install
npm run dev
```

The Vite development server proxies `/api` requests to FastAPI on port `8000`.

## Run order and delivery

Copy `backend/.env.example` to `backend/.env`, then configure the database and
JWT settings. Start MongoDB as a replica set because order creation uses
transactions.

```powershell
npm run dev:orders
```

The Express order API listens on port `5000` by default (`ORDER_API_PORT`).
Run this command from the repository root, in a separate terminal.
The frontend's order service uses `VITE_API_URL`, defaulting to
`http://localhost:5000/api`, and reads the signed-in user's token from
`localStorage` under `freshcart_token`.

Order routes:

- `POST /api/orders`
- `GET /api/orders/my-orders`
- `GET /api/orders/:id`
- `GET /api/orders/:id/track`
- `PATCH /api/orders/:id/cancel`
- `PATCH /api/orders/:id/status`
- `GET /api/orders/history`

## Tests

Run the cart and checkout backend tests:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

Build the customer frontend:

```powershell
cd frontend
npm run build
```

## Collaboration

The project is developed by a six-member team using feature branches and pull
requests. Pull the latest `main` before starting work, keep changes within the
assigned module, and resolve integration conflicts with the affected module
owners before merging.
