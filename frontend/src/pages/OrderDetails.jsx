import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import OrderStatusBadge from "../components/OrderStatusBadge";
import { orderService } from "../services/orderService";

export default function OrderDetails() {
  const { id } = useParams();
  const [order, setOrder] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    orderService.getOrder(id).then(setOrder).catch(requestError =>
      setError(requestError.response?.data?.message || "Unable to load order"));
  }, [id]);

  if (error) return <div className="error-state" role="alert">{error}</div>;
  if (!order) return <div className="loading-state">Loading order details...</div>;

  const address = order.deliveryAddress;
  return (
    <section className="details-page">
      <Link className="back-link" to="/orders">← Back to My Orders</Link>
      <header className="details-heading">
        <div>
          <span className="eyebrow">Order details</span>
          <h1>{order.orderId}</h1>
          <time dateTime={order.createdAt}>{new Date(order.createdAt).toLocaleString()}</time>
        </div>
        <OrderStatusBadge status={order.orderStatus} />
      </header>

      <div className="details-grid">
        <section className="details-panel">
          <h2>Customer & delivery</h2>
          <dl>
            <dt>Customer</dt><dd>{order.userId?.name || "Customer"}</dd>
            <dt>Phone</dt><dd>{address.phone}</dd>
            <dt>Address</dt>
            <dd>{address.name}<br />{address.line1}{address.line2 ? `, ${address.line2}` : ""}<br />
              {address.city}, {address.state} {address.postalCode}</dd>
          </dl>
        </section>
        <section className="details-panel">
          <h2>Payment</h2>
          <dl>
            <dt>Method</dt><dd>{order.paymentMethod}</dd>
            <dt>Status</dt><dd>{order.paymentStatus}</dd>
            <dt>Estimated delivery</dt>
            <dd>{order.estimatedDeliveryDate ? new Date(order.estimatedDeliveryDate).toLocaleDateString() : "Not available"}</dd>
          </dl>
        </section>
      </div>

      <section className="details-panel product-details">
        <h2>Ordered products</h2>
        {order.products.map(product => (
          <div className="detail-product" key={product.productId}>
            {product.productImage
              ? <img src={product.productImage} alt={product.productName} />
              : <div className="product-placeholder" aria-hidden="true">FC</div>}
            <div><strong>{product.productName}</strong><span>Quantity: {product.quantity}</span></div>
            <div><span>{formatMoney(product.price)} each</span><strong>{formatMoney(product.subtotal)}</strong></div>
          </div>
        ))}
        <dl className="totals">
          <dt>Subtotal</dt><dd>{formatMoney(order.subtotal)}</dd>
          <dt>Delivery charge</dt><dd>{formatMoney(order.deliveryCharge)}</dd>
          <dt>Discount</dt><dd>- {formatMoney(order.discount)}</dd>
          <dt className="grand-total">Final total</dt><dd className="grand-total">{formatMoney(order.totalAmount)}</dd>
        </dl>
      </section>
    </section>
  );
}

function formatMoney(amount) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(amount);
}
