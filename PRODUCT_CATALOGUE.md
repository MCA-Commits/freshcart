# FreshCart Product Catalogue & Search

The catalogue is a React module backed by the existing Python FastAPI application. Product records are stored in MongoDB; the current cart and checkout modules remain on their existing SQLite database. Catalogue pages use separate routes and API paths, so the existing home, cart, and checkout screens are preserved.

## Requirements

- Python 3.10 or newer
- Node.js and npm
- MongoDB running locally, or a MongoDB connection string

## Start the FastAPI backend

From the repository root, open a terminal:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload --port 8000
```

Set `MONGODB_URI`, `MONGODB_DATABASE`, and `MONGODB_COLLECTION` in `backend/.env` for your MongoDB instance. The catalogue uses a separate `catalogue_products` collection so it does not collide with the inventory module's `products` collection. The existing cart and checkout modules continue to use their configured `DATABASE_URL`.

In another backend terminal, seed the 17 Indian-priced sample grocery products:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.product_seed
```

The seed command upserts by SKU; it does not delete other products.

## Start the React frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL (normally `http://localhost:5173`). The Vite `/api` proxy forwards requests to FastAPI on port `8000`. Set `VITE_API_URL` in `frontend/.env` only if the catalogue API is hosted at another base path; the default is `/api/catalogue`.

The catalogue pages are available at:

- `http://localhost:5173/products`
- `http://localhost:5173/products/<product-id>`

If the API cannot be reached, the frontend shows its 17 bundled sample products and an explicit offline-mode warning. This is demo data, not live MongoDB or inventory data.

## API

Catalogue endpoints are prefixed with `/api/catalogue/products` to avoid changing the existing `/api/products` response used by the home/cart integration.

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/api/catalogue/products` | List products; supports `q`, `category`, `minPrice`, `maxPrice`, `availability`, and `sort` |
| GET | `/api/catalogue/products/search?q=apple` | Search product name and category |
| GET | `/api/catalogue/products/category/:category` | List products in a category |
| GET | `/api/catalogue/products/:id` | Get product details |
| POST | `/api/catalogue/products` | Create a product |
| PUT | `/api/catalogue/products/:id` | Update a product |
| DELETE | `/api/catalogue/products/:id` | Delete a product |

Supported `sort` values are `price-asc`, `price-desc`, `name-asc`, `name-desc`, and `latest`. Availability is `available` or `unavailable`; products with zero stock or an elapsed expiry date are unavailable. Product details show SKU, stock quantity, low-stock threshold, and expiry date when present. The product detail Add to Cart button is a UI preview and does not change the existing cart.

Product images are stored as URLs in MongoDB. Missing or failed images use a placeholder.
Product write endpoints are intended for trusted development use; add the existing authentication and admin-role checks before exposing them publicly.

## Inventory stock

Inventory lookup is optional. Set `INVENTORY_API_URL` in `backend/.env` to the inventory service base URL, for example:

```env
INVENTORY_API_URL=http://localhost:8001/api/inventory
```

The catalogue looks up inventory records by SKU and uses their quantity, low-stock threshold, active status, and expiry date. Products without a matching SKU continue to use catalogue stock. When the inventory URL is configured but the service is unavailable or returns invalid data, the API reports an explicit error rather than presenting stale stock as live.

Run the inventory FastAPI service on port `8001` while the main FreshCart API uses port `8000`; see [the inventory module guide](./inventory-management/README.md) for its setup.
