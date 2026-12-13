# FreshCart API integration

The React application uses the Python FastAPI service in `app/` for
authentication, addresses, cart, checkout, customer orders, and the product
catalogue. MongoDB is the persistence layer, configured with `MONGO_URI` in
`.env`. The catalogue has its own `catalogue_products` collection and
`/api/catalogue/products` routes; the existing `/api/products` home-page
contract is unchanged.

## Local setup

From `backend/`, create `.env` from `.env.example`, install dependencies, and
start the API:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

MongoDB must be available before starting FastAPI. The API initializes
collection indexes and seeds demo data when the corresponding collections are
empty, including the catalogue products.
The demo customer is `customer@freshcart.local` / `Password123!`.

The React/Vite dev server runs on port `5173` and proxies `/api` requests to
FastAPI on port `8000`. Do not start the legacy Express order server for the
customer React flow; order listing, tracking, and cancellation are implemented
by the FastAPI `/api/orders` routes.

## Tests

Tests use an isolated in-memory MongoDB mock:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
