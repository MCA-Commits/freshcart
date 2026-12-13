# 🛒 FreshCart – Online Grocery Delivery System

**FreshCart** is a full-stack online grocery delivery web application developed to simplify everyday grocery shopping. It provides customers with an interface to explore grocery products, manage their shopping carts, apply coupons, manage delivery addresses, place orders and track their purchases.

The application also provides administrative interfaces for managing customers, monitoring sales and maintaining product inventory.

The project follows a modular development approach, with frontend and backend responsibilities separated to support collaborative development and easier maintenance.

---

## 📌 Table of Contents

1. [Project Overview](#-project-overview)
2. [Key Features](#-key-features)
3. [Technology Stack](#-technology-stack)
4. [Application Architecture](#-application-architecture)
5. [Project Structure](#-project-structure)
6. [Application Modules](#-application-modules)
7. [Installation and Setup](#-installation-and-setup)
8. [Environment Configuration](#-environment-configuration)
9. [Running the Application](#-running-the-application)
10. [Application Routes](#-application-routes)
11. [API Overview](#-api-overview)
12. [Database Design](#-database-design)
13. [Testing and Build](#-testing-and-build)
14. [Git and GitHub Workflow](#-git-and-github-workflow)
15. [Development Guidelines](#-development-guidelines)
16. [Future Enhancements](#-future-enhancements)
17. [Project Information](#-project-information)

---

## 🎯 Project Overview

FreshCart aims to provide a convenient and organized online grocery shopping experience.

Customers can:

- Browse available grocery products.
- Search and filter products.
- View individual product details.
- Register and log in to their accounts.
- Add products to their shopping cart.
- Update product quantities and remove items.
- Apply and remove discount coupons.
- Manage delivery addresses.
- Complete the checkout process.
- View previous orders and order details.
- Track order status.

Administrators can access dedicated dashboards for customer management, sales monitoring and inventory administration.

## ✨ Key Features

### 1. User Authentication and Profile Management
- Customer registration and login.
- JWT-based authentication.
- Secure authenticated API requests.
- Logout functionality and token invalidation.
- Forgot-password and reset-password workflows.
- View and update customer profiles.
- Change account passwords.
- Role-based access for administrators.

### 2. Product Catalogue and Search
- Display available grocery products.
- View detailed product information.
- Browse products by category.
- Search products using keywords.
- Filter products by category.
- Sort product listings.
- Display product images, pricing and availability.

### 3. Shopping Cart and Checkout
- Add products to the cart.
- Update product quantities.
- Remove individual cart items.
- Clear the shopping cart.
- Calculate cart subtotal and total.
- Apply and remove discount coupons.
- Display delivery charges and discounts.
- Check product stock availability.
- Select delivery addresses.
- Place orders through the checkout process.

### 4. Order and Delivery Management
- Create orders through checkout.
- View order history.
- View individual order details.
- Access order confirmation pages.
- Track order status.
- Display order-related information.

### 5. Admin Dashboard and Customer Management
- Dedicated administrator interface.
- Dashboard overview.
- Customer information management.
- Order and sales overview.
- Sales reporting and analytics.

### 6. Inventory and Product Administration
- Admin-side inventory dashboard.
- Product administration.
- Category management.
- Stock quantity monitoring.
- Stock availability management.
- Stock movement history.
- Expiry-date monitoring.
- Low-stock monitoring.

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | React.js 18 | Component-based user interface |
| Build Tool | Vite 5 | Development server and production bundling |
| Routing | React Router DOM 6 | Application navigation |
| Styling | Bootstrap 5 and CSS | Responsive UI and styling |
| HTTP Communication | Fetch API | Frontend-backend communication |
| Backend | Python FastAPI | REST API and application logic |
| Database | MongoDB | Persistent application data |
| Database Driver | PyMongo | MongoDB connectivity |
| Authentication | JWT | Token-based authentication |
| Password Security | bcrypt | Password hashing |
| Data Validation | Pydantic | Request and data validation |
| Backend Server | Uvicorn | ASGI application server |
| Testing | Pytest | Backend testing |
| Version Control | Git | Source code management |
| Collaboration | GitHub | Branching, pull requests and code review |
| IDE | Visual Studio Code / Antigravity | Development environment |

---

## 🏗️ Application Architecture

FreshCart follows a client-server architecture.

The frontend communicates with the backend through RESTful APIs. The backend processes requests, applies business rules and interacts with MongoDB.

### Architecture Flow

```text
                 CUSTOMER / ADMIN
                        |
                        |
                        v
              REACT.JS FRONTEND
                 (Vite + React)
                        |
                        |
                 HTTP / REST API
                        |
                        v
                PYTHON FASTAPI
                        |
          +-------------+-------------+
          |             |             |
          v             v             v
      ROUTES /      CONTROLLERS    SERVICES
      ENDPOINTS     / LOGIC        / LOGIC
          |             |             |
          +-------------+-------------+
                        |
                        v
                    PY MONGO
                        |
                        v
                    MONGODB
```

### Frontend Architecture

The React application is organized around:

- Components – Reusable interface elements.
- Pages – Individual application screens.
- Context – Shared authentication and cart state.
- API – Centralized communication with the backend.
- Admin – Administrative dashboard.
- Inventory – Inventory administration interface.
- Styles – Application styling.

### Backend Architecture

The FastAPI backend separates responsibilities into:

- Routes – Define API endpoints.
- Controllers – Handle request processing and application operations.
- Models – Define and validate request data.
- Middleware – Handle authentication and request-related processing.
- Services – Implement reusable business logic.
- Config – Database and application configuration.

---

## 📁 Project Structure

```text
freshcart/
│
├── backend/
│   │
│   ├── app/
│   │   ├── main.py
│   │   │
│   │   ├── config/
│   │   │   ├── database.py
│   │   │   └── settings.py
│   │   │
│   │   ├── controllers/
│   │   │
│   │   ├── middleware/
│   │   │
│   │   ├── models/
│   │   │
│   │   ├── routes/
│   │   │
│   │   ├── services/
│   │   │
│   │   ├── data/
│   │   │
│   │   └── seed.py
│   │
│   ├── tests/
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   │
│   ├── public/
│   │
│   ├── src/
│   │   ├── api/
│   │   │   └── client.js
│   │   │
│   │   ├── components/
│   │   │
│   │   ├── context/
│   │   │   ├── AuthContext.jsx
│   │   │   └── CartContext.jsx
│   │   │
│   │   ├── pages/
│   │   │
│   │   ├── admin/
│   │   │
│   │   ├── inventory/
│   │   │
│   │   ├── styles/
│   │   │
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── PRODUCT_CATALOGUE.md
├── package.json
├── package-lock.json
├── .gitignore
└── README.md
```

### Why This Structure?

| Directory / File | Responsibility |
|---|---|
| backend/app | Main backend application |
| backend/app/config | Database and environment configuration |
| backend/app/controllers | Application request processing |
| backend/app/middleware | Authentication and request middleware |
| backend/app/models | Request and data schemas |
| backend/app/routes | API endpoint definitions |
| backend/app/services | Reusable business logic |
| backend/tests | Backend test cases |
| frontend/src/api | Centralized API communication |
| frontend/src/components | Reusable React components |
| frontend/src/context | Shared application state |
| frontend/src/pages | Customer-facing application pages |
| frontend/src/admin | Administrator dashboard |
| frontend/src/inventory | Inventory management interface |
| frontend/src/styles | CSS files |
| App.jsx | Main application routing |
| main.jsx | React application entry point |
| vite.config.js | Vite configuration and API proxy |

---

## 🧩 Application Modules

FreshCart is developed using six independent functional modules.

| Module | Responsibility |
|---|---|
| Module 1 | User Authentication and Profile |
| Module 2 | Product Catalogue and Search |
| Module 3 | Shopping Cart and Checkout |
| Module 4 | Order and Delivery Management |
| Module 5 | Admin Dashboard and Customer Management |
| Module 6 | Inventory and Product Administration |

### Module 1 – User Authentication and Profile

Handles customer account creation, login, authentication, logout and profile-related operations.

### Module 2 – Product Catalogue and Search

Handles product display, product details, categories, keyword search, filtering and sorting.

### Module 3 – Shopping Cart and Checkout

Handles cart operations, quantity management, coupon application, price calculations and checkout.

### Module 4 – Order and Delivery Management

Handles order creation, order history, order details, order confirmation and delivery tracking.

### Module 5 – Admin Dashboard and Customer Management

Provides administrative insights, customer information, order overview and sales reporting.

### Module 6 – Inventory and Product Administration

Handles product administration, stock availability, inventory updates, categories and stock history.

---

## ⚙️ Installation and Setup

### Prerequisites

Install the following before starting development:

| Software | Requirement |
|---|---|
| Node.js | Compatible with Vite 5 |
| npm | Included with Node.js |
| Python | 3.10 or later recommended |
| MongoDB | Local MongoDB installation or MongoDB connection URI |
| Git | Latest stable version |
| Visual Studio Code | Recommended IDE |

### Step 1 – Clone the Repository

```bash
git clone https://github.com/MCA-Commits/freshcart.git
```

Navigate to the project directory:

```bash
cd freshcart
```

### Step 2 – Install Frontend Dependencies

From the root project directory:

```bash
npm install
```

The root `package.json` uses npm workspaces to manage the frontend package.

### Step 3 – Set Up the Backend Environment

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

**Windows:**

```bash
python -m venv .venv
```

Activate it:

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

### Step 4 – Configure Environment Variables

Create a `.env` file inside the backend directory.

Copy the configuration from `.env.example` and update the values according to your environment.

```env
PORT=8000

MONGO_URI=mongodb://127.0.0.1:27017/freshcart

MONGODB_FALLBACK=
MONGOMOCK_DATA_PATH=

JWT_SECRET=replace-with-a-long-random-secret

FREE_DELIVERY_THRESHOLD=500
STANDARD_DELIVERY_CHARGE=40

CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

**Important:**
- Keep database credentials and secret keys private.
- Do not commit your actual `.env` file.
- Use a strong JWT secret for deployment.
- Start MongoDB before running the backend when using a MongoDB connection.
- The project also includes an optional `mongomock` fallback for development.

---

## 🚀 Running the Application

FreshCart runs as two separate development processes.

### Terminal 1 – Start the Backend

Open a terminal:

```bash
cd freshcart/backend
```

Activate the virtual environment if it is not already active:

```bash
.venv\Scripts\activate
```

Start FastAPI:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API health endpoint:

```text
http://127.0.0.1:8000/api/health
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### Terminal 2 – Start the Frontend

Open another terminal in the root project directory:

```bash
cd freshcart
```

Start the Vite development server:

```bash
npm run dev
```

Frontend URL:

```text
http://localhost:5173
```

### Application Startup Flow

```text
1. Start MongoDB
       |
       v
2. Start FastAPI Backend
       |
       v
3. Start React Frontend
       |
       v
4. Open localhost:5173
       |
       v
5. Use FreshCart
```

---

## 🌐 Application Routes

The following routes are configured in the React application.

| Route | Description |
|---|---|
| `/` | Product catalogue / Home |
| `/products` | Product listing |
| `/products/:id` | Product details |
| `/login` | Customer login |
| `/admin-login` | Administrator login |
| `/forgot-password` | Password recovery |
| `/reset-password/:token` | Password reset |
| `/profile` | Customer profile |
| `/addresses` | Delivery address management |
| `/cart` | Shopping cart |
| `/checkout` | Checkout |
| `/order-confirmation/:orderId` | Order confirmation |
| `/orders` | Customer order history |
| `/orders/:id` | Order details |
| `/orders/:id/track` | Order tracking |
| `/admin` | Admin dashboard |
| `/inventory` | Inventory dashboard |

Access to administrative routes is protected by role checks in the frontend. Backend authorization should also be enforced for protected API operations.

---

## 🔌 API Overview

The frontend communicates with FastAPI using HTTP requests.

The centralized API client is located at:

```text
frontend/src/api/client.js
```

The backend organizes endpoints into route modules.

### Authentication and Profile

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/register` | Register a customer |
| POST | `/api/auth/login` | Authenticate a user |
| POST | `/api/auth/logout` | Log out |
| GET | `/api/auth/me` | Get authenticated user |
| POST | `/api/auth/forgot-password` | Request password recovery |
| POST | `/api/auth/reset-password/{token}` | Reset password |
| PUT | `/api/users/me` | Update profile |
| PUT | `/api/users/change-password` | Change password |
| POST | `/api/auth/password-strength` | Check password strength |

### Product Catalogue

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/products` | Retrieve products |

Supported query parameters include:

- `q` – Product search.
- `category` – Category filtering.
- `sort` – Product sorting.

### Shopping Cart

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/cart` | Retrieve cart |
| POST | `/api/cart/items` | Add an item |
| PATCH | `/api/cart/items/{productId}` | Update quantity |
| DELETE | `/api/cart/items/{productId}` | Remove an item |
| DELETE | `/api/cart` | Clear cart |
| GET | `/api/cart/coupons` | Retrieve available coupons |
| POST | `/api/cart/apply-coupon` | Apply a coupon |
| DELETE | `/api/cart/remove-coupon` | Remove a coupon |

### Address Management

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/addresses` | Retrieve addresses |
| POST | `/api/addresses` | Add an address |
| PUT | `/api/addresses/{addressId}` | Update an address |
| PATCH | `/api/addresses/{addressId}/default` | Set default address |
| DELETE | `/api/addresses/{addressId}` | Delete an address |

### Checkout

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/checkout/summary` | Retrieve checkout summary |
| POST | `/api/checkout/place-order` | Place an order |

### Orders

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/orders/my-orders` | Retrieve customer orders |
| GET | `/api/orders/{orderId}` | Retrieve an individual order |

**Note:** This is a documented overview of the endpoints verified in the frontend API client and authentication route source. Consult the interactive FastAPI documentation at `/docs` for the complete backend API specification.

---

## 🗄️ Database Design

FreshCart uses MongoDB as its primary database.

The backend connects to MongoDB through PyMongo.

The database name used by the default local connection is:

```text
freshcart
```

### Main Collections

| Collection | Purpose |
|---|---|
| users | Customer and administrator accounts |
| products | Product and inventory information |
| catalogue_products | Catalogue product records |
| carts | Customer shopping carts |
| addresses | Customer delivery addresses |
| coupons | Discount coupon information |
| coupon_usages | Coupon usage records |
| orders | Customer orders |
| token_blacklists | Invalidated authentication tokens |
| categories | Product categories |
| stock_movements | Inventory movement history |

The backend creates indexes for frequently accessed fields, including email, product categories, user carts, order identifiers and stock movement timestamps.

### Database Fallback

The backend also supports an optional in-memory MongoDB-compatible development mode using `mongomock`.

To enable it:

```env
MONGODB_FALLBACK=mongomock
```

This mode can save database mutations to a JSON snapshot. It is intended for development and testing, not as a replacement for a production database.

---

## 🧪 Testing and Build

### Backend Testing

Activate the backend virtual environment and execute:

```bash
cd backend
pytest -v
```

### Frontend Production Build

From the project root:

```bash
npm run build
```

### Frontend Preview

```bash
npm run preview
```

The frontend build output is generated in:

```text
frontend/dist/
```

---

## 🌿 Git and GitHub Workflow

FreshCart is developed collaboratively using Git and GitHub.

Each team member works on an assigned feature branch to keep development organized and reduce conflicts.

### Branch Naming Convention

```text
feature/user-auth-profile
feature/product-catalogue-search
feature/cart-checkout
feature/order-delivery
feature/admin-dashboard
feature/inventory-management
```

### 1. Clone the Repository

```bash
git clone https://github.com/MCA-Commits/freshcart.git
cd freshcart
```

### 2. Switch to Main

```bash
git checkout main
git pull origin main
```

### 3. Create Your Feature Branch

```bash
git checkout -b feature/your-module-name
```

### 4. Make Changes and Commit

```bash
git add .
git commit -m "Add module functionality"
```

### 5. Push the Feature Branch

```bash
git push -u origin feature/your-module-name
```

### 6. Create a Pull Request

1. Open the repository on GitHub.
2. Select the Pull Requests section.
3. Create a new pull request.
4. Select your feature branch as the source.
5. Select `main` as the destination.
6. Describe your changes.
7. Request code review from teammates.
8. Merge after approval.

### Git Workflow

```text
       MAIN BRANCH
            |
            |
      Create Feature
         Branch
            |
            v
      Develop Module
            |
            v
       Commit Changes
            |
            v
       Push to GitHub
            |
            v
      Create Pull Request
            |
            v
       Code Review
            |
            v
      Resolve Conflicts
            |
            v
        Merge to Main
```

---

## 📋 Development Guidelines

To maintain consistency across the project:

- Follow the existing project structure.
- Work only on your assigned feature branch.
- Do not push unfinished work directly to `main`.
- Use reusable React components wherever possible.
- Keep API communication centralized.
- Follow existing backend route and service conventions.
- Validate user input.
- Maintain consistent naming conventions.
- Avoid duplicate implementations.
- Test changes before creating pull requests.
- Use meaningful commit messages.
- Coordinate before modifying shared files.
- Never commit sensitive configuration or credentials.

---

## 🔮 Future Enhancements

Potential improvements for future versions include:

- Online payment gateway integration.
- Real-time delivery tracking.
- Email and SMS notifications.
- Product reviews and ratings.
- Wishlist functionality.
- Advanced sales analytics.
- Personalized product recommendations.
- Improved mobile experience.
- Automated deployment pipeline.
- Enhanced security monitoring.

---

## 🎓 Project Information

| Item | Details |
|---|---|
| Project Name | FreshCart |
| Project Type | Full-Stack Web Application |
| Domain | E-Commerce / Online Grocery Delivery |
| Frontend | React.js |
| Backend | Python FastAPI |
| Database | MongoDB |
| Authentication | JWT |
| Development Approach | Modular Team Development |
| Version Control | Git and GitHub |
| IDE | Visual Studio Code / Antigravity |
| Academic Programme | Master of Computer Applications (MCA) |

---

## 👥 Team Collaboration

FreshCart is a collaborative MCA development project.

The application is divided into six functional modules, with individual contributors responsible for their assigned features.

Each module is developed on a separate Git feature branch and integrated into the main application through pull requests and code reviews.

---

## 📄 License

This project is developed for academic and educational purposes.

---

**Developed with ❤️ by the FreshCart Team.**

**Repository:** https://github.com/MCA-Commits/freshcart.git