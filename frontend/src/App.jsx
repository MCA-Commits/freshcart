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

function AdminRoute() {
  const { user, authLoading } = useAuth();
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
              Please sign in with an administrator account (demo: <code>admin@freshcart.local</code> /{" "}
              <code>Admin@1234</code>) to view sales analytics, customer monitoring, and reports.
            </p>
            <Link to="/login" state={{ from: "/admin" }} className="btn btn-success">
              Go to Login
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
          <p className="mb-2 small">
            You are signed in as <strong>{user.email}</strong> ({user.role}). Only administrators can access the Admin Dashboard.
          </p>
          <Link to="/" className="btn btn-sm btn-outline-danger">
            Back to Catalogue
          </Link>
        </div>
      </div>
    );
  }
  return (
    <Suspense fallback={<PageFallback label="Loading Admin Dashboard..." />}>
      <AdminDashboard />
    </Suspense>
  );
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <CartProvider>
          <Navbar />
          <Routes>
            <Route path="/" element={<CataloguePage />} />
            <Route path="/products" element={<CataloguePage />} />
            <Route
              path="/products/:id"
              element={
                <Suspense fallback={<PageFallback label="Loading product..." />}>
                  <ProductDetails />
                </Suspense>
              }
            />
            <Route path="/login" element={<LoginPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password/:token" element={<ResetPasswordPage />} />
            <Route path="/profile" element={<ProfilePage />} />
            <Route path="/addresses" element={<AddressesPage />} />
            <Route path="/cart" element={<CartPage />} />
            <Route path="/checkout" element={<CheckoutPage />} />
            <Route path="/order-confirmation/:orderId" element={<OrderConfirmationPage />} />
            <Route path="/orders" element={<MyOrders />} />
            <Route path="/orders/:id" element={<OrderDetails />} />
            <Route path="/orders/:id/track" element={<OrderTracking />} />
            <Route path="/admin" element={<AdminRoute />} />
            <Route
              path="/inventory"
              element={
                <Suspense fallback={<PageFallback label="Loading Inventory Dashboard..." />}>
                  <InventoryDashboard />
                </Suspense>
              }
            />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </CartProvider>
      </AuthProvider>
    </BrowserRouter>
  );
}
