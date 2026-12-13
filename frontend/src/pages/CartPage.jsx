import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useCart } from '../context/CartContext';
import { useAuth } from '../context/AuthContext';
import PriceSummary from '../components/PriceSummary';
import CouponBox from '../components/CouponBox';

export default function CartPage() {
  const { user, authLoading } = useAuth();
  const {
    cart,
    loading,
    updateQuantity,
    removeItem,
    clearCart,
    applyCoupon,
    removeCoupon
  } = useCart();
  const [actionError, setActionError] = useState('');
  const [busyProductId, setBusyProductId] = useState('');
  const [clearing, setClearing] = useState(false);
  const navigate = useNavigate();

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
          Please <Link to="/login">sign in</Link> to view and manage your shopping cart.
        </div>
      </div>
    );
  }

  const handleQuantityChange = async (productId, nextQuantity) => {
    if (nextQuantity < 1) return;
    setActionError('');
    setBusyProductId(productId);
    try {
      await updateQuantity(productId, nextQuantity);
    } catch (err) {
      setActionError(err.message);
    } finally {
      setBusyProductId('');
    }
  };

  const handleRemove = async (productId) => {
    setActionError('');
    setBusyProductId(productId);
    try {
      await removeItem(productId);
    } catch (err) {
      setActionError(err.message);
    } finally {
      setBusyProductId('');
    }
  };

  const handleClearCart = async () => {
    setActionError('');
    setClearing(true);
    try {
      await clearCart();
    } catch (err) {
      setActionError(err.message);
    } finally {
      setClearing(false);
    }
  };

  if (loading && cart.items.length === 0) {
    return (
      <div className="container text-center py-5">
        <div className="spinner-border text-success" role="status" />
        <p className="text-muted mt-2">Loading your cart...</p>
      </div>
    );
  }

  if (cart.items.length === 0) {
    return (
      <div className="container">
        <div className="card shadow-sm text-center p-5">
          <h3 className="mb-2">Your FreshCart is empty</h3>
          <p className="text-muted mb-4">
            Browse fresh groceries and add items to your cart to get started.
          </p>
          <div>
            <Link to="/" className="btn btn-success">
              Browse Products
            </Link>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="container pb-5">
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h2 className="mb-0">Shopping Cart ({cart.itemCount} items)</h2>
        <button
          type="button"
          className="btn btn-outline-danger btn-sm"
          onClick={handleClearCart}
          disabled={clearing}
        >
          {clearing ? 'Clearing...' : 'Clear Cart'}
        </button>
      </div>

      {actionError && <div className="alert alert-danger">{actionError}</div>}
      {cart.couponNotice && <div className="alert alert-warning">{cart.couponNotice}</div>}
      {cart.hasStockIssues && (
        <div className="alert alert-warning">
          Some items in your cart have stock or availability issues. Please adjust quantities or
          remove unavailable items before checking out.
        </div>
      )}

      <div className="row g-4">
        <div className="col-lg-8">
          <div className="card shadow-sm">
            <div className="list-group list-group-flush">
              {cart.items.map((item) => {
                const isBusy = busyProductId === item.productId;
                return (
                  <div key={item.productId} className="list-group-item p-3">
                    <div className="row align-items-center g-3">
                      <div className="col-3 col-sm-2">
                        <img
                          src={item.image || 'https://placehold.co/120x90?text=Item'}
                          alt={item.name}
                          className="img-fluid rounded"
                        />
                      </div>

                      <div className="col-9 col-sm-4">
                        <h6 className="mb-1">{item.name}</h6>
                        <div className="small text-muted">
                          {item.unit} • ₹{Number(item.price).toFixed(2)} each
                        </div>
                        {item.stockIssue && (
                          <div className="text-danger small fw-semibold mt-1">
                            {item.stockIssue}
                          </div>
                        )}
                      </div>

                      <div className="col-6 col-sm-3">
                        <div className="input-group input-group-sm" style={{ maxWidth: '125px' }}>
                          <button
                            type="button"
                            className="btn btn-outline-secondary"
                            onClick={() => handleQuantityChange(item.productId, item.quantity - 1)}
                            disabled={isBusy || item.quantity <= 1}
                            aria-label={`Decrease quantity for ${item.name}`}
                          >
                            -
                          </button>
                          <input
                            type="text"
                            className="form-control text-center"
                            value={item.quantity}
                            readOnly
                            aria-label={`Quantity for ${item.name}`}
                          />
                          <button
                            type="button"
                            className="btn btn-outline-secondary"
                            onClick={() => handleQuantityChange(item.productId, item.quantity + 1)}
                            disabled={
                              isBusy ||
                              !item.isAvailable ||
                              item.quantity >= item.availableStock
                            }
                            aria-label={`Increase quantity for ${item.name}`}
                          >
                            +
                          </button>
                        </div>
                        <div className="small text-muted mt-1">
                          Stock: {item.availableStock}
                        </div>
                      </div>

                      <div className="col-6 col-sm-3 text-end">
                        <div className="fw-bold mb-1">
                          ₹{Number(item.lineTotal).toFixed(2)}
                        </div>
                        <button
                          type="button"
                          className="btn btn-link btn-sm text-danger p-0 text-decoration-none"
                          onClick={() => handleRemove(item.productId)}
                          disabled={isBusy}
                        >
                          Remove
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        <div className="col-lg-4">
          <CouponBox
            appliedCoupon={cart.appliedCoupon}
            onApply={applyCoupon}
            onRemove={removeCoupon}
            disabled={cart.items.length === 0}
          />

          <PriceSummary
            pricing={cart.pricing}
            appliedCoupon={cart.appliedCoupon}
            actionSlot={
              <button
                type="button"
                className="btn btn-success w-100"
                disabled={cart.items.length === 0 || cart.hasStockIssues}
                onClick={() => navigate('/checkout')}
              >
                Proceed to Checkout
              </button>
            }
          />
        </div>
      </div>
    </div>
  );
}
