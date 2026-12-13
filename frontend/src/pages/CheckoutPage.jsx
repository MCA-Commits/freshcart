import React, { useEffect, useRef, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { checkoutApi } from '../api/client';
import { useAuth } from '../context/AuthContext';
import { useCart } from '../context/CartContext';
import AddressSelector from '../components/AddressSelector';
import PriceSummary from '../components/PriceSummary';

export default function CheckoutPage() {
  const { user, authLoading } = useAuth();
  const { refreshCart } = useCart();
  const navigate = useNavigate();

  const [cart, setCart] = useState(null);
  const [addresses, setAddresses] = useState([]);
  const [selectedAddressId, setSelectedAddressId] = useState('');
  const [paymentMethod, setPaymentMethod] = useState('COD');
  const [upiId, setUpiId] = useState('');
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  // Stable idempotency key per checkout attempt prevents duplicate order creation on double-clicks/retries
  const idempotencyKeyRef = useRef(
    typeof crypto !== 'undefined' && crypto.randomUUID
      ? crypto.randomUUID()
      : `chk-${Date.now()}-${Math.random().toString(36).slice(2)}`
  );

  useEffect(() => {
    if (authLoading) return;
    if (!user) {
      setLoading(false);
      return;
    }

    setLoading(true);
    checkoutApi
      .getSummary()
      .then((res) => {
        setCart(res.cart);
        const list = res.addresses || [];
        setAddresses(list);
        const defaultAddr = list.find((a) => a.isDefault) || list[0];
        if (defaultAddr) {
          setSelectedAddressId(defaultAddr.id);
        }
      })
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [user, authLoading]);

  if (authLoading) {
    return (
      <div className="container text-center py-5">
        <div className="spinner-border text-success" role="status" />
      </div>
    );
  }

  if (!user) {
    return (
      <div className="container">
        <div className="alert alert-info">
          Please <Link to="/login">sign in</Link> to proceed with checkout.
        </div>
      </div>
    );
  }

  if (loading) {
    return (
      <div className="container text-center py-5">
        <div className="spinner-border text-success" role="status" />
        <p className="text-muted mt-2">Preparing checkout...</p>
      </div>
    );
  }

  if (!cart || cart.items.length === 0) {
    return (
      <div className="container">
        <div className="card shadow-sm p-5 text-center">
          <h4 className="mb-2">Your cart is empty</h4>
          <p className="text-muted mb-4">Add groceries to your cart before proceeding to checkout.</p>
          <div>
            <Link to="/" className="btn btn-success">
              Go to Catalogue
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const handleAddressCreated = (newAddress) => {
    setAddresses((prev) => [newAddress, ...prev]);
    setSelectedAddressId(newAddress.id);
  };

  const handlePlaceOrder = async () => {
    if (submitting) return;
    setError('');

    if (!selectedAddressId) {
      setError('Please select or add a delivery address before placing your order.');
      return;
    }

    if (paymentMethod === 'UPI') {
      const cleanUpi = upiId.trim();
      if (!/^[a-zA-Z0-9._-]{2,}@[a-zA-Z]{2,}$/.test(cleanUpi)) {
        setError('Please enter a valid demo UPI ID (e.g., customer@upi).');
        return;
      }
    }

    setSubmitting(true);
    try {
      const res = await checkoutApi.placeOrder(
        {
          addressId: selectedAddressId,
          paymentMethod,
          upiId: paymentMethod === 'UPI' ? upiId.trim() : undefined
        },
        idempotencyKeyRef.current
      );

      await refreshCart();
      navigate(`/order-confirmation/${res.order.id}`, {
        state: { order: res.order }
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="container pb-5">
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h2 className="mb-0">Checkout</h2>
        <Link to="/cart" className="btn btn-outline-secondary btn-sm">
          Back to Cart
        </Link>
      </div>

      {error && <div className="alert alert-danger">{error}</div>}
      {cart.couponNotice && <div className="alert alert-warning">{cart.couponNotice}</div>}
      {cart.hasStockIssues && (
        <div className="alert alert-warning">
          Some items have stock issues. Please return to your cart to update quantities.
        </div>
      )}

      <div className="row g-4">
        <div className="col-lg-8">
          <AddressSelector
            addresses={addresses}
            selectedAddressId={selectedAddressId}
            onSelectAddress={setSelectedAddressId}
            onAddressCreated={handleAddressCreated}
          />

          <div className="card shadow-sm mb-3">
            <div className="card-header bg-white fw-semibold">Payment Method</div>
            <div className="card-body">
              <div className="form-check mb-2">
                <input
                  id="payCod"
                  type="radio"
                  name="paymentMethod"
                  className="form-check-input"
                  checked={paymentMethod === 'COD'}
                  onChange={() => setPaymentMethod('COD')}
                />
                <label htmlFor="payCod" className="form-check-label fw-semibold">
                  Cash on Delivery (COD)
                </label>
                <div className="small text-muted">Pay with cash or UPI upon delivery.</div>
              </div>

              <div className="form-check">
                <input
                  id="payUpi"
                  type="radio"
                  name="paymentMethod"
                  className="form-check-input"
                  checked={paymentMethod === 'UPI'}
                  onChange={() => setPaymentMethod('UPI')}
                />
                <label htmlFor="payUpi" className="form-check-label fw-semibold">
                  Demo UPI Payment
                </label>
                <div className="small text-muted">
                  Demonstration only — no real financial transaction is processed.
                </div>
              </div>

              {paymentMethod === 'UPI' && (
                <div className="mt-3" style={{ maxWidth: '320px' }}>
                  <label className="form-label small">Demo UPI ID *</label>
                  <input
                    type="text"
                    className="form-control form-control-sm"
                    placeholder="e.g. aarav@upi"
                    value={upiId}
                    onChange={(e) => setUpiId(e.target.value)}
                  />
                </div>
              )}
            </div>
          </div>

          <div className="card shadow-sm">
            <div className="card-header bg-white fw-semibold">
              Order Items ({cart.itemCount})
            </div>
            <ul className="list-group list-group-flush">
              {cart.items.map((item) => (
                <li
                  key={item.productId}
                  className="list-group-item d-flex justify-content-between align-items-center"
                >
                  <div>
                    <div className="fw-semibold">{item.name}</div>
                    <div className="small text-muted">
                      Qty: {item.quantity} × ₹{Number(item.price).toFixed(2)}
                    </div>
                  </div>
                  <span className="fw-semibold">₹{Number(item.lineTotal).toFixed(2)}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>

        <div className="col-lg-4">
          <PriceSummary
            pricing={cart.pricing}
            appliedCoupon={cart.appliedCoupon}
            actionSlot={
              <button
                type="button"
                className="btn btn-success w-100"
                disabled={submitting || cart.hasStockIssues || !selectedAddressId}
                onClick={handlePlaceOrder}
              >
                {submitting ? 'Placing Order...' : 'Confirm & Place Order'}
              </button>
            }
          />
        </div>
      </div>
    </div>
  );
}
