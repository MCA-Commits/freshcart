import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function LoginPage() {
  const { login, register } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const location = useLocation();

  const pendingCartItem = location.state?.pendingCartItem || null;
  const redirectAfterLogin = location.state?.from || '';

  const [isRegister, setIsRegister] = useState(false);
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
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
      setPhone('');
      setPassword('');
      setConfirmPassword('');
    } else {
      setEmail('customer@freshcart.local');
      setPassword('Password123!');
    }
  };

  const EMAIL_REGEX = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

  const isValidEmail = (value) => {
    const cleaned = value.trim();
    if (!cleaned || cleaned.includes('..') || !EMAIL_REGEX.test(cleaned)) {
      return false;
    }
    const [local, domain] = cleaned.split('@');
    return (
      !local.startsWith('.') &&
      !local.endsWith('.') &&
      !domain.startsWith('.') &&
      !domain.endsWith('.')
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const trimmedEmail = email.trim();
    const trimmedName = name.trim();
    const trimmedPhone = phone.replace(/\s+/g, '').trim();

    if (isRegister && trimmedName.length < 2) {
      setError('Name must be at least 2 characters long.');
      return;
    }

    if (isRegister && trimmedPhone && !/^[0-9]{10}$/.test(trimmedPhone)) {
      setError('Mobile number must be a valid 10-digit number.');
      return;
    }

    if (!isValidEmail(trimmedEmail)) {
      setError('Please enter a valid email address (e.g., name@example.com).');
      return;
    }

    if (!password) {
      setError('Password is required.');
      return;
    }

    if (isRegister) {
      if (password.length < 8) {
        setError('Password must be at least 8 characters long.');
        return;
      }
      if (!/[a-z]/.test(password) || !/[A-Z]/.test(password) || !/[\d\W_]/.test(password)) {
        setError('Password must include uppercase, lowercase, and at least one number or symbol.');
        return;
      }
      if (password !== confirmPassword) {
        setError('Passwords do not match.');
        return;
      }
    }

    setSubmitting(true);
    try {
      let signedInUser;
      if (isRegister) {
        signedInUser = await register(trimmedName, trimmedEmail, password, trimmedPhone);
      } else {
        signedInUser = await login(trimmedEmail, password);
      }

      if (pendingCartItem?.productId) {
        await addToCart(pendingCartItem.productId, pendingCartItem.quantity || 1);
        navigate('/cart', { replace: true });
      } else if (redirectAfterLogin) {
        navigate(redirectAfterLogin, { replace: true });
      } else if (signedInUser?.role === 'admin') {
        navigate('/admin', { replace: true });
      } else {
        navigate('/cart', { replace: true });
      }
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
              <div>
                <strong>Demo Customer:</strong> <code>customer@freshcart.local</code> /{' '}
                <code>Password123!</code>
              </div>
              <div className="mt-1">
                <strong>Demo Admin:</strong> <code>admin@freshcart.local</code> /{' '}
                <code>Admin@1234</code>
              </div>
            </div>
          )}

          {error && <div className="alert alert-danger py-2 small">{error}</div>}

          <form noValidate onSubmit={handleSubmit}>
            {isRegister && (
              <>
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
                <div className="mb-3">
                  <label className="form-label">Mobile Number (10 digits)</label>
                  <input
                    type="tel"
                    inputMode="numeric"
                    maxLength={10}
                    className="form-control"
                    placeholder="Optional 10-digit mobile number"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                  />
                </div>
              </>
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
                <div className="form-text">
                  At least 8 characters with uppercase, lowercase, and a number or symbol.
                </div>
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

            {!isRegister && (
              <div className="text-center mt-3 small">
                <Link to="/forgot-password" className="text-decoration-none text-success">
                  Forgot password?
                </Link>
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  );
}
