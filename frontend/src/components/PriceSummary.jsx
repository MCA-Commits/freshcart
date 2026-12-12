import React from 'react';

export default function PriceSummary({ pricing, appliedCoupon, actionSlot = null }) {
  const subtotal = Number(pricing?.subtotal || 0);
  const deliveryCharge = Number(pricing?.deliveryCharge || 0);
  const discount = Number(pricing?.discount || 0);
  const total = Number(pricing?.total || 0);
  const freeThreshold = Number(pricing?.freeDeliveryThreshold || 500);
  const amountForFreeDelivery = Math.max(0, freeThreshold - subtotal);

  return (
    <div className="card shadow-sm">
      <div className="card-header bg-white fw-semibold">Order Price Summary</div>
      <div className="card-body">
        <div className="d-flex justify-content-between mb-2">
          <span className="text-muted">Subtotal</span>
          <span>₹{subtotal.toFixed(2)}</span>
        </div>

        <div className="d-flex justify-content-between mb-2">
          <span className="text-muted">Delivery Charges</span>
          <span>
            {subtotal === 0 ? (
              '₹0.00'
            ) : deliveryCharge === 0 ? (
              <span className="text-success fw-semibold">FREE</span>
            ) : (
              `₹${deliveryCharge.toFixed(2)}`
            )}
          </span>
        </div>

        {subtotal > 0 && amountForFreeDelivery > 0 && (
          <div className="small text-muted mb-2">
            Add ₹{amountForFreeDelivery.toFixed(2)} more for free delivery.
          </div>
        )}

        {discount > 0 && (
          <div className="d-flex justify-content-between mb-2 text-success">
            <span>
              Discount {appliedCoupon?.code ? `(${appliedCoupon.code})` : ''}
            </span>
            <span>-₹{discount.toFixed(2)}</span>
          </div>
        )}

        <hr />

        <div className="d-flex justify-content-between fw-bold fs-5 mb-3">
          <span>Final Total</span>
          <span>₹{total.toFixed(2)}</span>
        </div>

        {actionSlot}
      </div>
    </div>
  );
}
