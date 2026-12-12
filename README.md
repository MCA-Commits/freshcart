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
🛒 FreshCart -- Online Grocery Delivery System
FreshCart is a full-stack online grocery delivery application designed
to make everyday grocery shopping convenient. Customers can browse and
search for grocery products, manage shopping carts, place orders, and
track deliveries. Administrators manage products, inventory, customers,
and orders.

The project uses a six-member modular development approach. Each member
develops an assigned module on an individual Git feature branch.
🎯 Project Objectives
- Provide a convenient online grocery shopping experience.
- Support customer registration, login, and profile management.
- Display grocery products with prices, images, and categories.
- Provide product search, filtering, and sorting.
- Enable cart management and checkout.
- Support order history, delivery tracking, and delivery updates.
- Provide administrative tools for customer, product, and inventory
  management.
- Support modular development and integration.
🛠️ Technology Stack
  Layer                Technology
  Frontend             React.js
Backend              Python FastAPI
Database             SQL
API Architecture     REST API
Version Control      Git
Repository Hosting   GitHub
IDE                  Antigravity IDE / Visual Studio Code
The team allocation guidelines do not identify the specific SQL
database engine. Confirm the database product and version with the
team.

👥 Team Members and Module Allocation
Module 1 -- User Authentication & Profile
Member 1: Kaviya Manjari
- User registration and login
- Logout functionality
- JWT authentication
- User profile management
- Address management
- Password management
Branch: feature/user-auth-profile
Module 2 -- Product Catalogue & Search
Member 2: Dhivyashree M
- Product listing and display
- Product details page
- Customer-facing category display
- Product search functionality
- Filters and sorting
- Product images
Branch: feature/product-catalogue-search
Module 3 -- Shopping Cart & Checkout
Member 3: Abinithi
- Add and remove products from the cart
- Update product quantities
- Cart management
- Total price calculation
- Discount calculation
- Checkout process
- Delivery address selection
Branch: feature/cart-checkout
Module 4 -- Order & Delivery Management
Member 4: Keerthana
- Order creation integration
- Order history
- Order details
- Order status management
- Delivery tracking
- Delivery updates
Branch: feature/order-delivery
Module 5 -- Admin Dashboard & Customer Management
Member 5: Divyaashree
- Admin dashboard UI
- Total customers and orders overview
- Sales analytics and charts
- Customer list and details
- Customer monitoring
- Daily, weekly, and monthly reports
Branch: feature/admin-dashboard
Module 6 -- Inventory & Product Administration
Member 6: Anuciya
- Admin-side product CRUD
- Add, edit, and delete products
- Stock quantity management
- Stock availability updates
- Low-stock alerts
- Product expiry tracking
- Stock history
- Admin-side category management
Branch: feature/inventory-management
🧩 Application Modules
  Module                              Main responsibility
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
🏗️ Project Architecture
The application is organized into three logical layers:
1. Presentation layer: React.js provides the customer-facing and
   administrative interfaces.
2. Application layer: Python FastAPI handles application logic and
   REST API requests.
3. Database layer: SQL stores and manages application data.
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
Modules should reuse existing components and APIs rather than
implementing duplicate functionality.
🌿 GitHub Collaboration Workflow
Each team member works only on their assigned feature branch in the
existing FreshCart repository.
Branch naming convention
  Member     Branch
  Member 1   feature/user-auth-profile
Member 2   feature/product-catalogue-search
Member 3   feature/cart-checkout
Member 4   feature/order-delivery
Member 5   feature/admin-dashboard
Member 6   feature/inventory-management
Create and publish a branch
Start from the latest main branch:
git checkout main
git pull origin main
Create your assigned branch:
git checkout -b feature/your-module-name
Publish it to GitHub:
git push -u origin feature/your-module-name
Check the active branch:
git branch
The asterisk (*) identifies the currently active branch.
Commit and push changes
git add .
git commit -m "Describe the implemented functionality"
git push
🎨 UI Design and Page Format
The common page design, UI format, layout, colours, and navigation will
be finalized and shared with all team members.

Until the common UI format is finalized:
- Do not independently change the overall application layout.
- Do not independently finalize or alter the shared theme, colours, or
  navigation.
- Keep module code organized and ready for integration.
- Reuse existing components wherever possible.
- Follow the finalized common design once it is shared.
⚙️ Development Guidelines
- One member is responsible for one assigned module and one working
  branch.
- Work only on your assigned feature branch.
- Do not commit unfinished work directly to main.
- Do not push code to another member's branch.
- Keep frontend, backend, and database responsibilities separated
  according to the existing project structure.
- Reuse existing components, APIs, and shared functionality.
- Coordinate with other members when your module depends on their data
  or functionality.
- Avoid duplicate functionality.
- Do not delete or overwrite existing project files without
  discussion.
- Communicate before modifying shared files.
- Maintain consistent naming conventions.
- Test your module before pushing changes.
- Commit work regularly with meaningful commit messages.
🔄 Integration and Merging
When a module is ready for integration:
1. Push completed changes to the assigned feature branch.
2. Create a Pull Request (PR) from the feature branch to main.
3. Inform the team before merging.
4. Review changes and check for integration issues.
5. Resolve merge conflicts collaboratively.
6. Merge only after review and approval.
7. Pull the latest main branch before beginning the next development
   cycle.
🔐 Security and Data Handling
- Use the project's established authentication and authorization
  mechanisms.
- Validate user input on the backend.
- Do not expose passwords, secret keys, or database credentials in
  source control.
- Keep environment-specific configuration out of committed files.
- Apply appropriate authorization checks to protected functionality.
🚀 Future Enhancements
Potential future enhancements include:
- Online payment gateway integration
- Real-time delivery tracking
- Email and SMS notifications
- Customer product reviews and ratings
- Wishlist functionality
- Advanced sales analytics
- Personalized product recommendations
- Mobile application support
🎓 Project Information
  Item                   Details
  Project Title          FreshCart -- Online Grocery Delivery System
Project Type           Full-Stack Web Application
Course                 Master of Computer Applications (MCA)
Development Approach   Collaborative Modular Development
Frontend               React.js
Backend                Python FastAPI
Database               SQL
Version Control        Git and GitHub
👥 Team Collaboration
FreshCart is developed collaboratively by a six-member team. Each member
develops and maintains an assigned module on an individual GitHub
branch. Modules are integrated after review and approval to deliver one
complete online grocery delivery application.
📄 License
This project is developed for academic and educational purposes.
