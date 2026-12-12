import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import OrderStatusBadge from "../components/OrderStatusBadge";
import OrderTrackingTimeline from "../components/OrderTrackingTimeline";
import { orderService } from "../services/orderService";

export default function OrderTracking() {
  const { id } = useParams();
  const [tracking, setTracking] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      setError("");
      setTracking(await orderService.trackOrder(id));
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Unable to load tracking");
    }
  }

  useEffect(() => {
    load();
    const interval = setInterval(load, 30000);
    return () => clearInterval(interval);
  }, [id]);

  if (error) return <div className="error-state" role="alert">{error}</div>;
  if (!tracking) return <div className="loading-state">Loading tracking details...</div>;

  return (
    <section className="tracking-page">
      <Link className="back-link" to="/orders">← Back to My Orders</Link>
      <header className="details-heading">
        <div><span className="eyebrow">Live status</span><h1>Track {tracking.orderId}</h1></div>
        <OrderStatusBadge status={tracking.currentStatus} />
      </header>
      <div className="tracking-summary">
        <div><span>Latest status</span><strong>{tracking.currentStatus}</strong></div>
        <div><span>Estimated delivery</span>
          <strong>{tracking.estimatedDeliveryDate ? new Date(tracking.estimatedDeliveryDate).toLocaleDateString() : "Not available"}</strong></div>
        <button className="button button--primary" onClick={load}>Refresh status</button>
      </div>
      {tracking.currentStatus === "Cancelled"
        ? <div className="error-state">This order was cancelled and will not proceed to delivery.</div>
        : <OrderTrackingTimeline currentStatus={tracking.currentStatus} statusHistory={tracking.statusHistory} />}
    </section>
  );
}
