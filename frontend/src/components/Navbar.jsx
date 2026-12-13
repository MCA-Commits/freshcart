import React from 'react';
import { Link, NavLink, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const { cart } = useCart();
  const location = useLocation();
  const flushLayout =
    location.pathname.startsWith('/admin') || location.pathname.startsWith('/inventory');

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
          {user?.role === 'admin' && (
            <>
              <NavLink className="nav-link" to="/admin">
                Admin
              </NavLink>
              <NavLink className="nav-link" to="/inventory">
                Inventory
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
              <button type="button" className="btn btn-sm btn-outline-light" onClick={logout}>
                Logout
              </button>
            </>
          ) : (
            <NavLink className="btn btn-sm btn-outline-light" to="/login">
              Login
            </NavLink>
          )}
        </div>
      </div>
    </nav>
  );
}
