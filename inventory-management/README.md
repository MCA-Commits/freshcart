# FreshCart Inventory Management

Module owner: **Anuciya (Member 6)**  
Frontend: **React + TypeScript**  
Backend: **Python + FastAPI**  
Database: **MongoDB** (PyMongo)

This module provides responsive admin workflows for products, categories, stock, expiry alerts, and stock history. It runs as a FastAPI service inside FreshCart and uses a MongoDB database configured independently from the existing Express application.

## Module structure

```text
inventory-management/
|-- frontend/
|   |-- src/
|   |   |-- App.tsx
|   |   |-- api.ts
|   |   |-- types.ts
|   |   |-- styles.css
|   |   `-- main.tsx
|   |-- .env.example
|   `-- package.json
|-- backend/
|   |-- app/
|   |   |-- database.py
|   |   |-- models.py
|   |   |-- seed.py
|   |   |-- schemas.py
|   |   |-- services.py
|   |   |-- routes.py
|   |   `-- main.py
|   |-- tests/test_inventory.py
|   |-- .env.example
|   `-- requirements.txt
`-- README.md
```

Categories are stored in the `categories` collection. Products and their stock movement history are stored together in `products`; MongoDB atomically updates the quantity and appends its movement to the same document, including on a standalone local server. The browser only calls the API; it never accesses the database directly. Product deletion archives the product so historical movements remain available. Embedded history is suitable for this starter module; high-volume production systems should move movements into a separate collection and use MongoDB transactions on a replica set, taking the 16 MB document limit into account.

## Request and data pipeline

```text
Admin
  -> responsive React inventory page
  -> inventory API client
  -> FastAPI route and Pydantic validation
  -> inventory service and PyMongo
  -> MongoDB collections: products (including stock_movements) / categories
  -> JSON response to React
```

Other FreshCart modules should get product and availability data through this API contract. Order placement must validate current stock with the inventory service; a UI availability badge is not a stock reservation.

## API contract

The inventory API has no login or token flow. All routes, including product/category changes and inventory reports, are open to clients that can reach the API. Use it only on a trusted local development machine; add server-side FreshCart authentication and admin-role checks before exposing it to a network.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/api/inventory/products` | Search/filter products; supports pagination |
| `POST` | `/api/inventory/products` | Create product and record initial stock |
| `GET` | `/api/inventory/products/{product_id}` | Get product details |
| `PATCH` | `/api/inventory/products/{product_id}` | Edit product details |
| `DELETE` | `/api/inventory/products/{product_id}` | Archive product |
| `GET` | `/api/inventory/categories` | List categories |
| `POST` | `/api/inventory/categories` | Create category |
| `PATCH` | `/api/inventory/categories/{category_id}` | Edit category |
| `DELETE` | `/api/inventory/categories/{category_id}` | Delete an unused category |
| `GET` | `/api/inventory/stock/alerts` | List active products at/below their threshold |
| `PATCH` | `/api/inventory/products/{product_id}/stock` | Adjust stock and record the reason |
| `GET` | `/api/inventory/stock/history` | Read paginated stock movement history |
| `GET` | `/api/inventory/expiry` | List products expiring by the requested date window |

The current prototype does not authenticate requests.

## Data model

- **Product:** SKU, name, description, category, price, quantity, low-stock threshold, active status, optional expiry date.
- **Category:** name, description, active status.
- **Stock movement:** embedded product ID/name snapshot, signed quantity change, reason, actor label, timestamp. Movements are append-only.

Availability is derived from active status, positive quantity, and the optional expiry date. This starter tracks one expiry date per product. If the store needs multiple lots with different expiry dates, add an inventory-batches table before using it for lot-level stock rotation.

## Responsive React UI

The admin app includes an inventory overview, product search and CRUD, category management, stock adjustment, low-stock and expiry panels, and stock history. Tables collapse into labelled product cards on narrow screens; navigation, forms, and summary cards adapt to mobile widths.

## Sample products and how to use the module

On startup, a fresh or product-empty database is populated with four categories and five example groceries: Honeycrisp Apples, Baby Spinach, Whole Milk, Sourdough Bread, and Jasmine Rice. Sample stock movements are added for items with starting stock. Seeding runs only when the products collection is empty, so restarting the app does not duplicate items. Set `SEED_SAMPLE_DATA=false` in `backend\.env` to disable it.

1. **Overview:** Check the sample totals, low-stock list, and expiry watch.
2. **Products:** Search the list, choose **Add product**, and enter a name, unique SKU, category, price, opening quantity, and optional expiry.
3. **Stock:** Use the `±` action on a product. Enter a positive number to receive stock or a negative number to reduce it, and include a reason.
4. **Categories:** Add or rename categories. A category with products assigned cannot be deleted until those products are moved.
5. **Stock history:** Review each recorded movement and its reason. New product opening stock and stock adjustments are recorded automatically.

Use the **Quick start** shortcuts on the overview to jump to products, adjust a sample item's stock, or open stock history. Sample products can be edited or archived like any other item.

## Local development (PowerShell)

1. Make sure MongoDB is running locally or copy a MongoDB Atlas connection string. Open a terminal in `inventory-management\backend`:

   ```powershell
   Copy-Item .env.example .env
   # Edit .env and set MONGODB_URI and MONGODB_DATABASE if needed
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements-dev.txt
   ```

2. Run the API locally:

   ```powershell
   uvicorn app.main:app --reload
   ```

   The API creates the required MongoDB indexes and seeds sample data on first startup. API docs are available at `http://localhost:8000/docs`.

3. In a second terminal, open `inventory-management\frontend`:

   ```powershell
   Copy-Item .env.example .env
   npm install
   npm run dev
   ```

4. Open the Vite URL. No token or login is needed in this local prototype.

This prototype intentionally has no authentication or authorization. Anyone who can reach the API can change products and stock. Keep it on a trusted local machine; add server-side FreshCart authentication and admin-role authorization before deployment. Stock history uses a placeholder actor label until authenticated identities are integrated.

## Pytest and VS Code

The development requirements include pytest. In VS Code, select `backend\.venv\Scripts\python.exe` with **Python: Select Interpreter** so Pylance resolves `import pytest` from the environment used for this module. The backend tests use `mongomock` and do not require a running MongoDB server.
