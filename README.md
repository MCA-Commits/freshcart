# 🛒 FreshCart -- Online Grocery Delivery System

FreshCart is a full-stack online grocery delivery application designed
to make everyday grocery shopping convenient. Customers can browse and
search for grocery products, manage shopping carts, place orders, and
track deliveries. Administrators manage products, inventory, customers,
and orders.

The project uses a six-member modular development approach. Each member
develops an assigned module on an individual Git feature branch.

## 🎯 Project Objectives

-   Provide a convenient online grocery shopping experience.
-   Support customer registration, login, and profile management.
-   Display grocery products with prices, images, and categories.
-   Provide product search, filtering, and sorting.
-   Enable cart management and checkout.
-   Support order history, delivery tracking, and delivery updates.
-   Provide administrative tools for customer, product, and inventory
    management.
-   Support modular development and integration.

## 🛠️ Technology Stack

  Layer                Technology
  -------------------- --------------------------------------
  Frontend             React.js (Vite + React Router)
  Backend              Python FastAPI
  Database             MongoDB (`freshcart`)
  API Architecture     REST API (JSON + JWT Bearer Auth)
  Version Control      Git & GitHub
  IDE                  Antigravity IDE / Visual Studio Code

## 👥 Team Members and Module Allocation

### Module 1 -- User Authentication & Profile

**Member 1: Kaviya Manjari**

-   User registration and login
-   Logout functionality
-   JWT authentication
-   User profile management
-   Address management
-   Password management

**Branch:** `feature/user-auth-profile`

### Module 2 -- Product Catalogue & Search

**Member 2: Dhivyashree M**

-   Product listing and display
-   Product details page
-   Customer-facing category display
-   Product search functionality
-   Filters and sorting
-   Product images

**Branch:** `feature/product-catalogue-search`

### Module 3 -- Shopping Cart & Checkout

**Member 3: Abinithi**

-   Add and remove products from the cart
-   Update product quantities
-   Cart management
-   Total price calculation
-   Discount calculation
-   Checkout process
-   Delivery address selection

**Branch:** `feature/cart-checkout`

### Module 4 -- Order & Delivery Management

**Member 4: Keerthana**

-   Order creation integration
-   Order history
-   Order details
-   Order status management
-   Delivery tracking
-   Delivery updates

**Branch:** `feature/order-delivery`

### Module 5 -- Admin Dashboard & Customer Management

**Member 5: Divyaashree**

-   Admin dashboard UI
-   Total customers and orders overview
-   Sales analytics and charts
-   Customer list and details
-   Customer monitoring
-   Daily, weekly, and monthly reports

**Branch:** `feature/admin-dashboard`

### Module 6 -- Inventory & Product Administration

**Member 6: Anuciya**

-   Admin-side product CRUD
-   Add, edit, and delete products
-   Stock quantity management
-   Stock availability updates
-   Low-stock alerts
-   Product expiry tracking
-   Stock history
-   Admin-side category management

**Branch:** `feature/inventory-management`

## 🧩 Application Modules

  -----------------------------------------------------------------------
  Module                              Main responsibility
  ----------------------------------- -----------------------------------
  User Authentication & Profile       Registration, login, profile,
                                      password, and address management

  Product Catalogue & Search          Product display, categories,
                                      search, filtering, and sorting

  Shopping Cart & Checkout            Cart operations, quantity updates,
                                      price and discount calculations,
                                      address selection, and checkout

  Order & Delivery Management         Order integration, order history,
                                      order status, and delivery updates

  Admin Dashboard & Customer          Dashboard overview, customer
  Management                          management, and sales reports

  Inventory & Product Administration  Product administration, stock
                                      management, expiry tracking, and
                                      categories
  -----------------------------------------------------------------------

## 🏗️ Project Architecture

The application is organized into three logical layers:

1.  **Presentation layer:** React.js provides the customer-facing and
    administrative interfaces.
2.  **Application layer:** Python FastAPI handles application logic and
    REST API requests.
3.  **Database layer:** SQL stores and manages application data.

``` text
Customer / Administrator
          |
          v
    React.js Frontend
          |
          v
      FastAPI REST API
          |
          v
        SQL Database
```

Modules should reuse existing components and APIs rather than
implementing duplicate functionality.

## 🌿 GitHub Collaboration Workflow

Each team member works only on their assigned feature branch in the
existing FreshCart repository.

### Branch naming convention

  Member     Branch
  ---------- ------------------------------------
  Member 1   `feature/user-auth-profile`
  Member 2   `feature/product-catalogue-search`
  Member 3   `feature/cart-checkout`
  Member 4   `feature/order-delivery`
  Member 5   `feature/admin-dashboard`
  Member 6   `feature/inventory-management`

### Create and publish a branch

Start from the latest `main` branch:

``` bash
git checkout main
git pull origin main
```

Create your assigned branch:

``` bash
git checkout -b feature/your-module-name
```

Publish it to GitHub:

``` bash
git push -u origin feature/your-module-name
```

Check the active branch:

``` bash
git branch
```

The asterisk (`*`) identifies the currently active branch.

### Commit and push changes

``` bash
git add .
git commit -m "Describe the implemented functionality"
git push
```

## 🎨 UI Design and Page Format

The common page design, UI format, layout, colours, and navigation will
be finalized and shared with all team members.

Until the common UI format is finalized:

-   Do not independently change the overall application layout.
-   Do not independently finalize or alter the shared theme, colours, or
    navigation.
-   Keep module code organized and ready for integration.
-   Reuse existing components wherever possible.
-   Follow the finalized common design once it is shared.

## ⚙️ Development Guidelines

-   One member is responsible for one assigned module and one working
    branch.
-   Work only on your assigned feature branch.
-   Do not commit unfinished work directly to `main`.
-   Do not push code to another member's branch.
-   Keep frontend, backend, and database responsibilities separated
    according to the existing project structure.
-   Reuse existing components, APIs, and shared functionality.
-   Coordinate with other members when your module depends on their data
    or functionality.
-   Avoid duplicate functionality.
-   Do not delete or overwrite existing project files without
    discussion.
-   Communicate before modifying shared files.
-   Maintain consistent naming conventions.
-   Test your module before pushing changes.
-   Commit work regularly with meaningful commit messages.

## 🔄 Integration and Merging

When a module is ready for integration:

1.  Push completed changes to the assigned feature branch.
2.  Create a Pull Request (PR) from the feature branch to `main`.
3.  Inform the team before merging.
4.  Review changes and check for integration issues.
5.  Resolve merge conflicts collaboratively.
6.  Merge only after review and approval.
7.  Pull the latest `main` branch before beginning the next development
    cycle.

## 🔐 Security and Data Handling

-   Use the project's established authentication and authorization
    mechanisms.
-   Validate user input on the backend.
-   Do not expose passwords, secret keys, or database credentials in
    source control.
-   Keep environment-specific configuration out of committed files.
-   Apply appropriate authorization checks to protected functionality.

## 🚀 Future Enhancements

Potential future enhancements include:

-   Online payment gateway integration
-   Real-time delivery tracking
-   Email and SMS notifications
-   Customer product reviews and ratings
-   Wishlist functionality
-   Advanced sales analytics
-   Personalized product recommendations
-   Mobile application support

## 🎓 Project Information

  Item                   Details
  ---------------------- ---------------------------------------------
  Project Title          FreshCart -- Online Grocery Delivery System
  Project Type           Full-Stack Web Application
  Course                 Master of Computer Applications (MCA)
  Development Approach   Collaborative Modular Development
  Frontend               React.js
  Backend                Python FastAPI
  Database               MongoDB
  Version Control        Git and GitHub

## 📁 Unified Project Structure

```text
freshcart/
├── backend/                  # Python FastAPI backend (MVC architecture, port 8000)
│   ├── app/
│   │   ├── main.py           # App entrypoint, CORS, exception handlers, startup seeding
│   │   ├── config/           # Environment settings & MongoDB connection/indexes
│   │   ├── middleware/       # JWT auth, password validation, admin role guard
│   │   ├── models/           # Pydantic schemas & MongoDB product collection models
│   │   ├── controllers/      # Request/response controllers per module
│   │   ├── routes/           # FastAPI APIRouter endpoint definitions (auth, products, cart, addresses, checkout, orders, admin, inventory)
│   │   ├── services/         # Business logic (pricing, orders, admin analytics, inventory sync)
│   │   ├── seed.py           # Initial customer/admin/coupon seeding
│   │   ├── product_seed.py   # 36 curated Indian grocery items with images
│   │   └── create_admin.py   # CLI tool to create/promote admin accounts
│   ├── tests/                # Pytest test suites
│   ├── .env.example
│   └── requirements.txt
├── frontend/                 # Single React.js + Vite frontend (port 5173)
│   ├── src/
│   │   ├── api/              # Unified API client + JWT storage
│   │   ├── context/          # AuthContext & CartContext
│   │   ├── components/       # Navbar, ProductCard, CartSummary, CouponBox, AddressSelector, OrderCard
│   │   ├── pages/            # Products, ProductDetails, Login, Profile, Addresses, Cart, Checkout, Orders
│   │   ├── admin/            # Admin Dashboard (Overview, Customers, Reports)
│   │   └── inventory/        # Inventory Management Dashboard (Overview, Products, Categories, History)
│   └── package.json
├── .gitignore
├── package.json
└── README.md
```

## ▶️ Running Locally

1. **Start MongoDB** (`mongodb://127.0.0.1:27017/freshcart` — viewable in MongoDB Compass).
2. **Backend (FastAPI)**:
   ```bash
   cd backend
   .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
   ```
3. **Frontend (React + Vite)**:
   ```bash
   cd frontend
   npm install
   npm run dev -- --host 127.0.0.1 --port 5173
   ```
4. **Demo Accounts** (auto-seeded on startup):
   - **Customer:** `customer@freshcart.local` / `Password123!`
   - **Admin:** `admin@freshcart.local` / `Admin@1234`
5. **Run Tests & Build**:
   ```bash
   cd backend && .venv\Scripts\python.exe -m pytest -v
   cd frontend && npm run build
   ```

## 👥 Team Collaboration

FreshCart is developed collaboratively by a six-member team. Each member
develops and maintains an assigned module on an individual GitHub
branch. Modules are integrated after review and approval to deliver one
complete online grocery delivery application.

## 📄 License

This project is developed for academic and educational purposes.
