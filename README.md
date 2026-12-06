# 🛒 FreshCart – Online Grocery Delivery System

## 📌 Project Overview

FreshCart is a full-stack online grocery delivery application developed to simplify the process of purchasing daily groceries through an online platform.

The application allows customers to browse grocery products, search for items, add products to their shopping cart, place orders, and track their deliveries.

An administrator manages the entire product catalogue, inventory, pricing, stock availability, and customer orders.

The project is developed using **React.js, Node.js, Express.js, and MongoDB**, following a modular development approach with five team members.

---

## 🎯 Project Objectives

- To provide a convenient online grocery shopping experience.
- To allow customers to register and securely log in.
- To display grocery products with prices, images, and categories.
- To provide search, filtering, and sorting functionality.
- To enable customers to manage their shopping carts and place orders.
- To provide order tracking and delivery status updates.
- To allow only authorized administrators to manage products and inventory.
- To maintain customer, product, and order information using MongoDB.

---

## 🛠️ Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React.js |
| Markup | HTML5 |
| Styling | CSS3, Bootstrap |
| Backend | Node.js |
| Backend Framework | Express.js |
| Database | MongoDB |
| Database ODM | Mongoose |
| API Architecture | REST API |
| Authentication | JSON Web Token (JWT) |
| Password Security | bcrypt |
| Version Control | Git |
| Repository Hosting | GitHub |
| Code Editor | Visual Studio Code |

---

## 👥 Team Members and Module Allocation

The project is divided into five independent modules.

### Module 1: User Authentication & Profile Management

**Responsibilities:**
- Customer registration.
- Customer login and logout.
- Password validation and secure password storage.
- JWT-based authentication.
- User profile management.
- Delivery address management.
- Role-based authorization.

**Pages:**
- Registration Page
- Login Page
- My Profile
- Address Management

### Module 2: Product Catalogue & Search Management

**Responsibilities:**
- Display available grocery products.
- Organize products into categories.
- Display product names, descriptions, prices, and images.
- Search products by name.
- Filter and sort products.
- Display offers and discounts.
- Display product availability.

**Pages:**
- Homepage
- Product Listing
- Product Details
- Categories

### Module 3: Shopping Cart & Checkout Management

**Responsibilities:**
- Add products to the shopping cart.
- Increase or decrease product quantities.
- Remove products from the cart.
- Calculate subtotal and total amount.
- Apply coupon codes.
- Select delivery addresses.
- Process checkout.
- Provide Cash on Delivery and demo UPI payment options.

**Pages:**
- Shopping Cart
- Checkout
- Payment
- Order Confirmation

### Module 4: Order & Delivery Management

**Responsibilities:**
- Place customer orders.
- Generate unique order IDs.
- Display previous orders.
- Track order status.
- Update delivery status.
- Handle order cancellation.
- Maintain order history.

**Pages:**
- My Orders
- Order Details
- Order Tracking

### Module 5: Admin Dashboard & Inventory Management

**Responsibilities:**
- Secure administrator login.
- Add new grocery products.
- Edit existing products.
- Delete products.
- Manage product categories.
- Update product prices.
- Manage stock availability.
- View and manage customer orders.
- Generate low-stock alerts.
- Display sales reports and dashboard statistics.

**Pages:**
- Admin Login
- Admin Dashboard
- Product Management
- Inventory Management
- Order Management

**Important:** Only authenticated administrators are allowed to add, edit, or delete products. These permissions are enforced through backend authorization.

---

## ⚙️ Project Architecture

The application follows a three-tier architecture:

1. **Presentation Layer:** React.js provides the user interface.
2. **Application Layer:** Node.js and Express.js handle business logic and REST API requests.
3. **Database Layer:** MongoDB stores users, products, categories, carts, and orders.

### Application Workflow

Customer → React Frontend → Express REST API → MongoDB Database

Admin → Admin Dashboard → Protected REST API → MongoDB Database

---

## 📂 Main Project Modules

| Module | Description |
|---|---|
| Authentication | Handles customer and admin authentication |
| Products | Manages product display, search, and categories |
| Cart | Handles shopping cart operations |
| Checkout | Manages checkout and payment selection |
| Orders | Manages order placement and tracking |
| Admin | Manages products, inventory, and orders |

---

## 🚀 Installation and Setup

### Prerequisites

Make sure the following software is installed:

- Node.js
- npm
- MongoDB or MongoDB Atlas account
- Git
- Visual Studio Code

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
```

### Step 2: Navigate to the Project

```bash
cd grocery-delivery
```

### Step 3: Install Frontend Dependencies

```bash
cd frontend
npm install
```

### Step 4: Install Backend Dependencies

Open another terminal:

```bash
cd backend
npm install
```

### Step 5: Configure Environment Variables

Create a `.env` file inside the backend directory.

```env
PORT=5000
MONGO_URI=your_mongodb_connection_string
JWT_SECRET=your_secret_key
NODE_ENV=development
```

Do not upload your `.env` file or expose database credentials and secret keys on GitHub.

### Step 6: Start the Backend Server

```bash
cd backend
npm run dev
```

### Step 7: Start the Frontend Server

Open another terminal:

```bash
cd frontend
npm run dev
```

The frontend and backend will run on their configured local development ports.

---

## 🔐 Security Features

- JWT-based authentication.
- Secure password hashing using bcrypt.
- Role-based access control.
- Protected admin routes.
- Backend validation of user inputs.
- Secure management of environment variables.
- Authorization checks for product management operations.

---

## 💳 Payment Options

The application provides demonstration payment options:

- Cash on Delivery (COD).
- Demo UPI payment.

**Note:** The UPI option is for demonstration purposes only and does not process actual financial transactions.

---

## 🗄️ Database Collections

The application is expected to maintain the following MongoDB collections:

| Collection | Purpose |
|---|---|
| Users | Customer and administrator details |
| Products | Grocery product information |
| Categories | Product categories |
| Carts | Customer shopping carts |
| Orders | Customer order information |
| Coupons | Discount and coupon information |
| Addresses | Customer delivery addresses |

---

## 🌿 GitHub Collaboration Workflow

The project is developed collaboratively using Git and GitHub.

Each team member should work on a separate feature branch.

### Create a New Branch

```bash
git checkout -b feature/module-name
```

### Check Current Branch

```bash
git branch
```

### Add Changes

```bash
git add .
```

### Commit Changes

```bash
git commit -m "Add module functionality"
```

### Push Changes to GitHub

```bash
git push origin feature/module-name
```

### Merge Changes

1. Open the GitHub repository.
2. Create a Pull Request.
3. Review the changes.
4. Resolve any merge conflicts.
5. Merge into the main branch.

**Important:** Do not directly push unfinished code to the main branch. Test your changes before creating a Pull Request.

---

## 🔮 Future Enhancements

- Online payment gateway integration.
- Real-time delivery tracking.
- Email and SMS notifications.
- Customer product reviews and ratings.
- Wishlist functionality.
- Advanced sales analytics.
- Personalized product recommendations.
- Mobile application support.

---

## 🎓 Project Information

**Project Title:** FreshCart – Online Grocery Delivery System

**Project Type:** Full-Stack Web Application

**Course:** Master of Computer Applications (MCA)

**Development Approach:** Collaborative Modular Development

**Version Control:** Git and GitHub

---

## 👨‍💻 Team

Developed collaboratively by a five-member team as part of an academic full-stack web development project.

---

## 📄 License

This project is developed for academic and educational purposes.