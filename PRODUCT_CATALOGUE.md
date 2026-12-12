# FreshCart Product Catalogue & Search

This module provides an independently runnable MERN implementation of the FreshCart product catalogue. It lives in the repository's `backend/` and `frontend/` directories and does not replace the separately documented application architecture.

## Requirements

- Node.js 20.19 or newer
- MongoDB running locally, or a MongoDB connection string

## Start the API

```powershell
cd backend
Copy-Item .env.example .env
npm install
npm run seed
npm run dev
```

Set `MONGODB_URI` in `backend/.env` to your MongoDB connection string if it differs from the local default. The API listens on port `5000` by default.

## Start the frontend

In another terminal:

```powershell
cd frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open the Vite URL (by default `http://localhost:5173`). Set `VITE_API_URL` in `frontend/.env` if the API runs at a different address.

## API

All endpoints are prefixed with `/api`:

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/products` | List products; supports `q`, `category`, `minPrice`, `maxPrice`, `availability`, and `sort` query parameters |
| GET | `/products/search?q=apple` | Search product name and category |
| GET | `/products/category/:category` | List products in a category |
| GET | `/products/:id` | Get product details |
| POST | `/products` | Create a product |
| PUT | `/products/:id` | Update a product |
| DELETE | `/products/:id` | Delete a product |
| GET | `/health` | API health check |

Supported `sort` values are `price-asc`, `price-desc`, `name-asc`, `name-desc`, and `latest`. Availability is `available` or `unavailable`. Product write endpoints validate the MongoDB schema; protect these administrative endpoints with the application's authentication and authorization middleware before exposing them publicly.

`npm run seed` upserts the sample catalogue without deleting other products. Product image URLs are stored in MongoDB; the frontend displays a placeholder if an image is absent or fails to load.
