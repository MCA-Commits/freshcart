import React, { useEffect, useState } from 'react';
import { cartApi } from '../api/client';

export default function CouponBox({ appliedCoupon, onApply, onRemove, disabled }) {
  const [code, setCode] = useState('');
  const [availableCoupons, setAvailableCoupons] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    cartApi
      .getCoupons()
      .then((res) => setAvailableCoupons(res.coupons || []))
      .catch(() => {});
  }, []);

  const handleApply = async (e) => {
    e.preventDefault();
    setError('');
    if (!code.trim()) {
      setError('Please enter a coupon code.');
      return;
    }

    setSubmitting(true);
    try {
      await onApply(code.trim().toUpperCase());
      setCode('');
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  const handleRemove = async () => {
    setError('');
    setSubmitting(true);
    try {
      await onRemove();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card shadow-sm mb-3">
      <div className="card-header bg-white fw-semibold">Apply Coupon</div>
      <div className="card-body">
        {appliedCoupon ? (
          <div className="d-flex justify-content-between align-items-center bg-light border rounded p-2">
            <div>
              <span className="badge bg-success me-2">{appliedCoupon.code}</span>
              <span className="small text-muted">{appliedCoupon.description}</span>
            </div>
            <button
              type="button"
              className="btn btn-sm btn-outline-danger"
              onClick={handleRemove}
              disabled={submitting || disabled}
            >
              Remove
            </button>
          </div>
        ) : (
          <form onSubmit={handleApply} className="d-flex gap-2">
            <input
              type="text"
              className="form-control"
              placeholder="Enter coupon code (e.g. FRESH10)"
              value={code}
              onChange={(e) => setCode(e.target.value.toUpperCase())}
              disabled={submitting || disabled}
            />
            <button
              type="submit"
              className="btn btn-outline-success"
              disabled={submitting || disabled}
            >
              {submitting ? 'Applying...' : 'Apply'}
            </button>
          </form>
        )}

        {error && <div className="text-danger small mt-2">{error}</div>}

        {!appliedCoupon && availableCoupons.length > 0 && (
          <div className="mt-3">
            <div className="small text-muted mb-1">Available Coupons:</div>
            <div className="d-flex flex-wrap gap-2">
              {availableCoupons.map((c) => (
                <button
                  key={c.code}
                  type="button"
                  className="btn btn-sm btn-light border"
                  onClick={() => setCode(c.code)}
                  title={c.description}
                >
                  {c.code} (Min ${Number(c.minOrderAmount).toFixed(2)})
                </button>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
