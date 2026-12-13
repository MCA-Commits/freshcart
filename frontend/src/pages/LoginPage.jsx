import React, { useEffect, useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';

export default function LoginPage({ adminMode = false }) {
  const { login, register, logout } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const location = useLocation();

  const pendingCartItem = location.state?.pendingCartItem || null;
  const redirectAfterLogin = location.state?.from || (adminMode ? '/admin' : '');
  const isAdminLogin = adminMode || redirectAfterLogin === '/admin';

  const [isRegister, setIsRegister] = useState(false);
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    setError('');
    setIsRegister(false);
    setEmail('');
    setPassword('');
    setName('');
    setPhone('');
    setConfirmPassword('');
  }, [adminMode]);

  const switchTab = (registerMode) => {
    setError('');
    setIsRegister(registerMode);
    setEmail('');
    setPhone('');
    setPassword('');
    setConfirmPassword('');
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
      if (isRegister && !isAdminLogin) {
        signedInUser = await register(trimmedName, trimmedEmail, password, trimmedPhone);
      } else {
        signedInUser = await login(trimmedEmail, password);
        if (isAdminLogin && signedInUser?.role !== 'admin') {
          logout();
          setError('Access denied: this account is not an administrator.');
          setSubmitting(false);
          return;
        }
        if (!isAdminLogin && signedInUser?.role === 'admin') {
          logout();
          setError('Administrator accounts must sign in using the Admin Login page.');
          setSubmitting(false);
          return;
        }
      }

      if (pendingCartItem?.productId) {
        await addToCart(pendingCartItem.productId, pendingCartItem.quantity || 1);
        navigate('/cart', { replace: true });
      } else if (redirectAfterLogin) {
        navigate(redirectAfterLogin, { replace: true });
      } else if (signedInUser?.role === 'admin') {
        navigate('/admin', { replace: true });
      } else if (location.state?.from) {
        navigate(location.state.from, { replace: true });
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
        {!isAdminLogin && (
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
        )}

        <div className="card-body p-4">
          <h4 className="mb-3">
            {isAdminLogin
              ? 'Admin Login'
              : isRegister
                ? 'Create Customer Account'
                : 'Customer Login'}
          </h4>

          {pendingCartItem && (
            <div className="alert alert-info py-2 small">
              Please log in or sign up to add <strong>{pendingCartItem.name}</strong> to your cart.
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
                : isRegister && !isAdminLogin
                  ? pendingCartItem
                    ? 'Sign Up & Add to Cart'
                    : 'Sign Up'
                  : pendingCartItem
                    ? 'Login & Add to Cart'
                    : isAdminLogin
                      ? 'Login as Admin'
                      : 'Login'}
            </button>

            {!isRegister && (
              <div className="d-flex justify-content-between mt-3 small">
                <Link to="/forgot-password" className="text-decoration-none text-success">
                  Forgot password?
                </Link>
                {isAdminLogin ? (
                  <Link to="/login" className="text-decoration-none text-muted">
                    Customer Login
                  </Link>
                ) : (
                  <Link to="/admin-login" className="text-decoration-none text-muted">
                    Admin Login
                  </Link>
                )}
              </div>
            )}
          </form>
        </div>
      </div>
    </div>
  );
}
