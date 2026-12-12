import React, { useEffect, useState } from 'react';
import { Link, useLocation, useParams } from 'react-router-dom';
import { integrationApi } from '../api/client';

export default function OrderConfirmationPage() {
  const { orderId } = useParams();
  const location = useLocation();
  const [order, setOrder] = useState(location.state?.order || null);
  const [loading, setLoading] = useState(!location.state?.order);
  const [error, setError] = useState('');

  useEffect(() => {
    if (order || !orderId) return;
    setLoading(true);
    integrationApi
      .getOrderById(orderId)
      .then((res) => setOrder(res.order))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false));
  }, [order, orderId]);

  if (loading) {
    return (
      <div className="container text-center py-5">
        <div className="spinner-border text-success" role="status" />
      </div>
    );
  }

  if (error || !order) {
    return (
      <div className="container">
        <div className="alert alert-danger">{error || 'Order details not found.'}</div>
        <Link to="/" className="btn btn-success">
          Back to Home
        </Link>
      </div>
    );
  }

  return (
    <div className="container pb-5">
      <div className="card shadow-sm">
        <div className="card-body p-4">
          <div className="alert alert-success">
            <h4 className="alert-heading mb-1">Order Confirmed!</h4>
            <p className="mb-0">
              Thank you for shopping with FreshCart. Your order{' '}
              <strong>{order.orderNumber}</strong> has been placed.
            </p>
          </div>

          <div className="row g-4 mt-1">
            <div className="col-md-6">
              <h6>Delivery Address</h6>
              <p className="mb-1 fw-semibold">{order.deliveryAddress.fullName}</p>
              <p className="mb-1 small text-muted">
                {order.deliveryAddress.line1 || order.deliveryAddress.street}
                {order.deliveryAddress.line2 || order.deliveryAddress.landmark
                  ? `, ${order.deliveryAddress.line2 || order.deliveryAddress.landmark}`
                  : ''}
                , {order.deliveryAddress.city}, {order.deliveryAddress.state} -{' '}
                {order.deliveryAddress.pincode || order.deliveryAddress.postalCode}
              </p>
              <p className="small mb-0">Phone: {order.deliveryAddress.phone}</p>
            </div>

            <div className="col-md-6">
              <h6>Payment & Order Status</h6>
              <p className="mb-1 small">
                <strong>Order Status:</strong> <span className="badge bg-primary">{order.status}</span>
              </p>
              <p className="mb-1 small">
                <strong>Payment Method:</strong> {order.paymentMethod}
                {order.paymentDetails?.upiId ? ` (${order.paymentDetails.upiId})` : ''}
              </p>
              <p className="mb-0 small">
                <strong>Payment Status:</strong> {order.paymentDetails?.paymentStatus}
              </p>
            </div>
          </div>

          <hr />

          <h6>Items Ordered</h6>
          <ul className="list-group list-group-flush mb-3">
            {order.items.map((item) => (
              <li
                key={item.productId}
                className="list-group-item d-flex justify-content-between px-0"
              >
                <span>
                  {item.name} × {item.quantity}
                </span>
                <span>${Number(item.lineTotal).toFixed(2)}</span>
              </li>
            ))}
          </ul>

          <div className="ms-auto" style={{ maxWidth: '320px' }}>
            <div className="d-flex justify-content-between small mb-1">
              <span>Subtotal</span>
              <span>${Number(order.pricing.subtotal).toFixed(2)}</span>
            </div>
            <div className="d-flex justify-content-between small mb-1">
              <span>Delivery Charges</span>
              <span>${Number(order.pricing.deliveryCharge).toFixed(2)}</span>
            </div>
            {order.pricing.discount > 0 && (
              <div className="d-flex justify-content-between small text-success mb-1">
                <span>Discount ({order.pricing.couponCode})</span>
                <span>-${Number(order.pricing.discount).toFixed(2)}</span>
              </div>
            )}
            <div className="d-flex justify-content-between fw-bold border-top pt-2">
              <span>Total Paid / Payable</span>
              <span>${Number(order.pricing.total).toFixed(2)}</span>
            </div>
          </div>

          <div className="mt-4 d-flex gap-2">
            <Link to="/" className="btn btn-success">
              Continue Shopping
            </Link>
            <Link to="/cart" className="btn btn-outline-secondary">
              View Cart
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
