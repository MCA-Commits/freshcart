import React, { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { integrationApi } from '../api/client';

export default function ResetPasswordPage() {
  const { token } = useParams();
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [error, setError] = useState('');
  const [done, setDone] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (password !== confirm) {
      setError('Passwords do not match.');
      return;
    }
    setSubmitting(true);
    try {
      await integrationApi.resetPassword(token, password);
      setDone(true);
      setTimeout(() => navigate('/login'), 1800);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container pb-5" style={{ maxWidth: '460px' }}>
      <div className="card shadow-sm">
        <div className="card-body p-4">
          <h4 className="mb-3">Set a New Password</h4>
          {done ? (
            <div className="alert alert-success py-2 small">
              Password reset successfully! Redirecting to login...
            </div>
          ) : (
            <form onSubmit={handleSubmit}>
              {error && <div className="alert alert-danger py-2 small">{error}</div>}
              <div className="mb-3">
                <label className="form-label">New Password *</label>
                <input
                  type="password"
                  className="form-control"
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  required
                />
                <div className="form-text">
                  Min 8 chars with uppercase, lowercase, and a number or symbol.
                </div>
              </div>
              <div className="mb-3">
                <label className="form-label">Confirm Password *</label>
                <input
                  type="password"
                  className="form-control"
                  value={confirm}
                  onChange={(e) => setConfirm(e.target.value)}
                  required
                />
              </div>
              <button type="submit" className="btn btn-success w-100" disabled={submitting}>
                {submitting ? 'Resetting...' : 'Reset Password'}
              </button>
            </form>
          )}
          <div className="text-center mt-3 small">
            <Link to="/login" className="text-decoration-none text-success">
              Back to Login
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
