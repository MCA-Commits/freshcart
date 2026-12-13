import React, { useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function LoginPage() {
  const { login, register } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const location = useLocation();

  const pendingCartItem = location.state?.pendingCartItem || null;

  const [isRegister, setIsRegister] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('customer@freshcart.local');
  const [password, setPassword] = useState('Password123!');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const switchTab = (registerMode) => {
    setError('');
    setIsRegister(registerMode);
    if (registerMode) {
      setEmail('');
      setPassword('');
      setConfirmPassword('');
    } else {
      setEmail('customer@freshcart.local');
      setPassword('Password123!');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (isRegister) {
      if (password.length < 8) {
        setError('Password must be at least 8 characters long.');
        return;
      }
      if (password !== confirmPassword) {
        setError('Passwords do not match.');
        return;
      }
    }

    setSubmitting(true);
    try {
      if (isRegister) {
        await register(name.trim(), email.trim(), password);
      } else {
        await login(email.trim(), password);
      }

      if (pendingCartItem?.productId) {
        await addToCart(pendingCartItem.productId, pendingCartItem.quantity || 1);
      }
      navigate('/cart', { replace: true });
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container pb-5" style={{ maxWidth: '460px' }}>
      <div className="card shadow-sm">
        <div className="card-header bg-white pt-3 pb-0 border-bottom-0">
          <ul className="nav nav-tabs nav-fill">
            <li className="nav-item">
              <button
                type="button"
                className={`nav-link ${!isRegister ? 'active fw-semibold text-success' : 'text-muted'}`}
                onClick={() => switchTab(false)}
              >
                Login
              </button>
            </li>
            <li className="nav-item">
              <button
                type="button"
                className={`nav-link ${isRegister ? 'active fw-semibold text-success' : 'text-muted'}`}
                onClick={() => switchTab(true)}
              >
                Sign Up
              </button>
            </li>
          </ul>
        </div>

        <div className="card-body p-4">
          <h4 className="mb-3">{isRegister ? 'Create Customer Account' : 'Customer Login'}</h4>

          {pendingCartItem && (
            <div className="alert alert-info py-2 small">
              Please log in or sign up to add <strong>{pendingCartItem.name}</strong> to your cart.
            </div>
          )}

          {!isRegister && (
            <div className="alert alert-light border small py-2 mb-3">
              <strong>Demo Customer:</strong> <code>customer@freshcart.local</code> /{' '}
              <code>Password123!</code>
            </div>
          )}

          {error && <div className="alert alert-danger py-2 small">{error}</div>}

          <form onSubmit={handleSubmit}>
            {isRegister && (
              <div className="mb-3">
                <label className="form-label">Full Name *</label>
                <input
                  type="text"
                  className="form-control"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>
            )}

            <div className="mb-3">
              <label className="form-label">Email *</label>
              <input
                type="email"
                className="form-control"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>

            <div className="mb-3">
              <label className="form-label">Password *</label>
              <input
                type="password"
                className="form-control"
                value={password}
                minLength={isRegister ? 8 : undefined}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
              {isRegister && (
                <div className="form-text">Must be at least 8 characters.</div>
              )}
            </div>

            {isRegister && (
              <div className="mb-3">
                <label className="form-label">Confirm Password *</label>
                <input
                  type="password"
                  className="form-control"
                  value={confirmPassword}
                  onChange={(e) => setConfirmPassword(e.target.value)}
                  required
                />
              </div>
            )}

            <button type="submit" className="btn btn-success w-100" disabled={submitting}>
              {submitting
                ? 'Please wait...'
                : isRegister
                  ? pendingCartItem
                    ? 'Sign Up & Add to Cart'
                    : 'Sign Up'
                  : pendingCartItem
                    ? 'Login & Add to Cart'
                    : 'Login'}
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}
