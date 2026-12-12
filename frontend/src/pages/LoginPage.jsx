import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function LoginPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const [isRegister, setIsRegister] = useState(false);
  const [name, setName] = useState('');
  const [email, setEmail] = useState('customer@freshcart.local');
  const [phone, setPhone] = useState('');
  const [password, setPassword] = useState('FreshCart@123');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (isRegister && password !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    setSubmitting(true);
    try {
      if (isRegister) {
        await register({ name, email, phone, password });
      } else {
        await login(email, password);
      }
      navigate('/cart');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const switchMode = () => {
    setError('');
    setIsRegister((prev) => {
      const next = !prev;
      if (next) {
        setEmail('');
        setPassword('');
      } else {
        setEmail('customer@freshcart.local');
        setPassword('FreshCart@123');
      }
      return next;
    });
  };

  return (
    <div className="container" style={{ maxWidth: '460px' }}>
      <div className="card shadow-sm">
        <div className="card-body p-4">
          <h4 className="mb-3">{isRegister ? 'Create Your Account' : 'Welcome Back'}</h4>
          {!isRegister && (
            <div className="alert alert-light border small py-2 mb-3">
              <strong>Demo Customer:</strong> <code>customer@freshcart.local</code> /{' '}
              <code>FreshCart@123</code>
            </div>
          )}
          {error && <div className="alert alert-danger py-2 small">{error}</div>}

          <form onSubmit={handleSubmit}>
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
                  <label className="form-label">Mobile Number (10 digits) *</label>
                  <input
                    type="tel"
                    className="form-control"
                    maxLength={10}
                    placeholder="9876543210"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    required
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
                onChange={(e) => setPassword(e.target.value)}
                required
              />
              {isRegister && (
                <div className="form-text">
                  Min 8 chars with uppercase, lowercase, and number/symbol.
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
              {submitting ? 'Please wait...' : isRegister ? 'Sign Up' : 'Log In'}
            </button>
          </form>

          <div className="text-center mt-3">
            <button type="button" className="btn btn-link btn-sm" onClick={switchMode}>
              {isRegister ? 'Already registered? Log in' : 'New here? Create an account'}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
