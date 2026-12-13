# FreshCart Product Catalogue & Search

The product catalogue is the public landing page at `/` and is also available at `/products`; browsing, searching, filtering, and viewing product details do not require login. Product records are stored in the shared MongoDB database in a dedicated `catalogue_products` collection, separate from the cart/order integration's `products` collection. Cart and account actions continue to use their existing authentication.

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

Set `MONGO_URI` in `backend/.env` for your MongoDB instance. The application initializes the catalogue indexes and seeds 17 Indian grocery products with INR prices and pack sizes. On first startup after this catalogue update, the sample SKUs are refreshed to Indian-market data; any other products in the collection are retained. To rerun the standalone seed command, which upserts by SKU without deleting other products:

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m app.product_seed
```

## Start the React frontend

```powershell
cd frontend
npm install
npm run dev
```

Open the Vite URL (normally `http://localhost:5173`). The Vite `/api` proxy forwards requests to FastAPI on port `8000`. Set `VITE_CATALOGUE_API_URL` in `frontend/.env` only if the catalogue API is hosted at another base path; the default is `/api/catalogue`.

The catalogue pages are available at:

- `http://localhost:5173/products`
- `http://localhost:5173/products/<product-id>`

Prices are displayed with Indian locale grouping and the rupee symbol (₹). If the API cannot be reached, the frontend shows its 17 bundled Indian grocery sample products and an explicit offline-mode warning. This is demo data, not live MongoDB or inventory data.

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
