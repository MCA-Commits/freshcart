import React from 'react';
import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function Navbar() {
  const { user, logout } = useAuth();
  const { cart } = useCart();

  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-success mb-4">
      <div className="container">
        <Link className="navbar-brand fw-bold" to="/">
          FreshCart
        </Link>

        <div className="navbar-nav me-auto">
          <NavLink className="nav-link" to="/products">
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
        </div>

        <div className="d-flex align-items-center gap-2 text-white">
          {user ? (
            <>
              <span className="small">Hi, {user.name}</span>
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
