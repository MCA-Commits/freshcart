import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { integrationApi } from '../api/client';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [msg, setMsg] = useState({ type: '', text: '' });
  const [devLink, setDevLink] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setMsg({ type: '', text: '' });
    setDevLink('');
    setSubmitting(true);
    try {
      const res = await integrationApi.forgotPassword(email.trim());
      setMsg({ type: 'success', text: res.message });
      if (res.devResetLink) setDevLink(res.devResetLink);
    } catch (err) {
      setMsg({ type: 'danger', text: err.message });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container pb-5" style={{ maxWidth: '460px' }}>
      <div className="card shadow-sm">
        <div className="card-body p-4">
          <h4 className="mb-3">Forgot Password</h4>
          {msg.text && <div className={`alert alert-${msg.type} py-2 small`}>{msg.text}</div>}
          {devLink && (
            <div className="alert alert-info py-2 small">
              Dev mode link:{' '}
              <Link to={devLink} className="fw-semibold">
                Open Reset Password Page
              </Link>
            </div>
          )}
          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label">Registered Email *</label>
              <input
                type="email"
                className="form-control"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            <button type="submit" className="btn btn-success w-100" disabled={submitting}>
              {submitting ? 'Generating...' : 'Send Reset Link'}
            </button>
          </form>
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
