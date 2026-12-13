import React from 'react';
import { Link, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const { cart } = useCart();
  const location = useLocation();
  const navigate = useNavigate();

  const isAdmin = user?.role === 'admin';
  const onAdminLogin = location.pathname.startsWith('/admin-login');
  const flushLayout =
    location.pathname.startsWith('/admin') && !onAdminLogin
      ? true
      : location.pathname.startsWith('/inventory');

  const handleLogout = () => {
    const redirectTarget = isAdmin ? '/admin-login' : '/';
    logout();
    navigate(redirectTarget, { replace: true });
  };

  if (isAdmin) {
    return (
      <nav className={`navbar navbar-expand-lg navbar-dark bg-dark ${flushLayout ? 'mb-0' : 'mb-4'}`}>
        <div className="container">
          <Link className="navbar-brand fw-bold" to="/admin">
            FreshCart Admin
          </Link>

          <div className="navbar-nav me-auto">
            <NavLink className="nav-link" to="/admin">
              Admin Dashboard
            </NavLink>
            <NavLink className="nav-link" to="/inventory">
              Inventory
            </NavLink>
          </div>

          <div className="d-flex align-items-center gap-3 text-white">
            <span className="small text-white-50">Admin: {user.name}</span>
            <button type="button" className="btn btn-sm btn-outline-light" onClick={handleLogout}>
              Logout
            </button>
          </div>
        </div>
      </nav>
    );
  }

  if (onAdminLogin) {
    return (
      <nav className="navbar navbar-expand-lg navbar-dark bg-dark mb-4">
        <div className="container">
          <Link className="navbar-brand fw-bold" to="/admin-login">
            FreshCart Admin
          </Link>
          <div className="ms-auto">
            <NavLink className="btn btn-sm btn-outline-light" to="/">
              Customer Store
            </NavLink>
          </div>
        </div>
      </nav>
    );
  }

  return (
    <nav className={`navbar navbar-expand-lg navbar-dark bg-success ${flushLayout ? 'mb-0' : 'mb-4'}`}>
      <div className="container">
        <Link className="navbar-brand fw-bold" to="/">
          FreshCart
        </Link>

        <div className="navbar-nav me-auto">
          <NavLink className="nav-link" to="/" end>
            Catalogue
          </NavLink>
          <NavLink className="nav-link" to="/cart">
            Cart ({cart.itemCount || 0})
          </NavLink>
          <NavLink className="nav-link" to="/checkout">
            Checkout
          </NavLink>
          <NavLink className="nav-link" to="/orders">
            Orders
          </NavLink>
          {user && (
            <>
              <NavLink className="nav-link" to="/addresses">
                Addresses
              </NavLink>
              <NavLink className="nav-link" to="/profile">
                Profile
              </NavLink>
            </>
          )}
        </div>

        <div className="d-flex align-items-center gap-2 text-white">
          {user ? (
            <>
              <Link className="small text-white text-decoration-none" to="/profile">
                Hi, {user.name}
              </Link>
              <button type="button" className="btn btn-sm btn-outline-light" onClick={handleLogout}>
                Logout
              </button>
            </>
          ) : (
            <>
              <NavLink className="nav-link text-white-50 small px-2" to="/admin-login">
                Admin Login
              </NavLink>
              <NavLink className="btn btn-sm btn-outline-light" to="/login">
                Login
              </NavLink>
            </>
          )}
        </div>
      </div>
    </nav>
  );
}
