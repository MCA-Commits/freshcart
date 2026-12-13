import React, { Suspense, lazy } from "react";
import { BrowserRouter, Link, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider, useAuth } from "./context/AuthContext";
import { CartProvider } from "./context/CartContext";
import Navbar from "./components/Navbar";
import CartPage from "./pages/CartPage";
import CheckoutPage from "./pages/CheckoutPage";
import OrderConfirmationPage from "./pages/OrderConfirmationPage";
import LoginPage from "./pages/LoginPage";
import ProfilePage from "./pages/ProfilePage";
import AddressesPage from "./pages/AddressesPage";
import ForgotPasswordPage from "./pages/ForgotPasswordPage";
import ResetPasswordPage from "./pages/ResetPasswordPage";
import MyOrders from './pages/MyOrders';
import OrderDetails from './pages/OrderDetails';
import OrderTracking from './pages/OrderTracking';

const Products = lazy(() => import("./pages/Products"));
const ProductDetails = lazy(() => import("./pages/ProductDetails"));
const AdminDashboard = lazy(() => import("./admin/AdminDashboard"));
const InventoryDashboard = lazy(() => import("./inventory/InventoryDashboard"));

function PageFallback({ label = "Loading..." }) {
  return (
    <div className="container py-5 text-center" role="status">
      <div className="spinner-border text-success" aria-hidden="true" />
      <span className="visually-hidden">{label}</span>
    </div>
  );
}

function CataloguePage() {
  return (
    <Suspense fallback={<PageFallback label="Loading product catalogue..." />}>
      <Products />
    </Suspense>
  );
}

function AdminRoute({ area = "Admin Dashboard", path = "/admin", children }) {
  const { user, authLoading, logout } = useAuth();
  if (authLoading) {
    return <PageFallback label="Checking admin session..." />;
  }
  if (!user) {
    return (
      <div className="container py-5" style={{ maxWidth: "520px" }}>
        <div className="card shadow-sm">
          <div className="card-body p-4">
            <h4 className="mb-2">Admin Login Required</h4>
            <p className="text-muted small mb-3">
              Please sign in with an administrator account to access {area}.
            </p>
            <Link to="/admin-login" state={{ from: path }} className="btn btn-success">
              Go to Admin Login
            </Link>
          </div>
        </div>
      </div>
    );
  }
  if (user.role !== "admin") {
    return (
      <div className="container py-5" style={{ maxWidth: "520px" }}>
        <div className="alert alert-danger">
          <h5 className="alert-heading">Admin Access Required</h5>
          <p className="mb-3 small">
            You are signed in as <strong>{user.email}</strong> ({user.role}). Only administrators can access {area}.
          </p>
          <div className="d-flex gap-2">
            <Link to="/" className="btn btn-sm btn-outline-danger">
              Back to Catalogue
            </Link>
            <Link
              to="/admin-login"
              state={{ from: path }}
              onClick={logout}
              className="btn btn-sm btn-danger"
            >
              Sign Out & Open Admin Login
            </Link>
          </div>
        </div>
      </div>
    );
  }
  return (
    <Suspense fallback={<PageFallback label={`Loading ${area}...`} />}>
      {children}
    </Suspense>
  );
}

function CustomerRoute({ children }) {
  const { user, authLoading } = useAuth();
  if (authLoading) {
    return <PageFallback label="Loading FreshCart..." />;
  }
  if (user?.role === "admin") {
    return <Navigate to="/admin" replace />;
  }
  return children;
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <CartProvider>
          <Navbar />
          <Routes>
            <Route path="/" element={<CustomerRoute><CataloguePage /></CustomerRoute>} />
            <Route path="/products" element={<CustomerRoute><CataloguePage /></CustomerRoute>} />
            <Route
              path="/products/:id"
              element={
                <CustomerRoute>
                  <Suspense fallback={<PageFallback label="Loading product..." />}>
                    <ProductDetails />
                  </Suspense>
                </CustomerRoute>
              }
            />
            <Route path="/login" element={<CustomerRoute><LoginPage /></CustomerRoute>} />
            <Route path="/admin-login" element={<LoginPage adminMode />} />
            <Route path="/forgot-password" element={<CustomerRoute><ForgotPasswordPage /></CustomerRoute>} />
            <Route path="/reset-password/:token" element={<CustomerRoute><ResetPasswordPage /></CustomerRoute>} />
            <Route path="/profile" element={<CustomerRoute><ProfilePage /></CustomerRoute>} />
            <Route path="/addresses" element={<CustomerRoute><AddressesPage /></CustomerRoute>} />
            <Route path="/cart" element={<CustomerRoute><CartPage /></CustomerRoute>} />
            <Route path="/checkout" element={<CustomerRoute><CheckoutPage /></CustomerRoute>} />
            <Route path="/order-confirmation/:orderId" element={<CustomerRoute><OrderConfirmationPage /></CustomerRoute>} />
            <Route path="/orders" element={<CustomerRoute><MyOrders /></CustomerRoute>} />
            <Route path="/orders/:id" element={<CustomerRoute><OrderDetails /></CustomerRoute>} />
            <Route path="/orders/:id/track" element={<CustomerRoute><OrderTracking /></CustomerRoute>} />
            <Route
              path="/admin"
              element={
                <AdminRoute area="Admin Dashboard" path="/admin">
                  <AdminDashboard />
                </AdminRoute>
              }
            />
            <Route
              path="/inventory"
              element={
                <AdminRoute area="Inventory Dashboard" path="/inventory">
                  <InventoryDashboard />
                </AdminRoute>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </CartProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
