import { Link } from "react-router-dom";
import OrderStatusBadge from "./OrderStatusBadge";

export default function OrderCard({ order, onCancel }) {
  const canCancel = ["Pending", "Confirmed"].includes(order.orderStatus);
  return (
    <article className="order-card">
      <header className="order-card__header">
        <div>
          <span className="order-label">Order</span>
          <h2>{order.orderId}</h2>
          <time dateTime={order.createdAt}>{new Date(order.createdAt).toLocaleString()}</time>
        </div>
        <OrderStatusBadge status={order.orderStatus} />
      </header>

      <div className="order-card__products">
        {order.products.map(product => (
          <div className="order-product" key={product.productId}>
            {product.productImage
              ? <img src={product.productImage} alt={product.productName} />
              : <div className="product-placeholder" aria-hidden="true">FC</div>}
            <div>
              <strong>{product.productName}</strong>
              <span>Qty: {product.quantity}</span>
            </div>
            <strong>{formatMoney(product.subtotal)}</strong>
          </div>
        ))}
      </div>

      <footer className="order-card__footer">
        <div className="payment-summary">
          <span>{order.paymentMethod} · {order.paymentStatus}</span>
          <strong>Total: {formatMoney(order.totalAmount)}</strong>
        </div>
        <div className="order-actions">
          <Link className="button button--secondary" to={`/orders/${order._id}`}>View Details</Link>
          <Link className="button button--secondary" to={`/orders/${order._id}/track`}>Track Order</Link>
          {canCancel && <button className="button button--danger" onClick={() => onCancel(order)}>Cancel Order</button>}
        </div>
      </footer>
    </article>
  );
}

function formatMoney(amount) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(amount);
}
