import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import CancelOrderModal from "../components/CancelOrderModal";
import OrderCard from "../components/OrderCard";
import { useAuth } from "../context/AuthContext";
import { orderService } from "../services/orderService";

const filters = ["All Orders", "Pending", "Confirmed", "Packed", "Out for Delivery", "Delivered", "Cancelled"];

export default function MyOrders() {
  const { user, authLoading } = useAuth();
  const [orders, setOrders] = useState([]);
  const [filter, setFilter] = useState("All Orders");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState(null);
  const [success, setSuccess] = useState("");

  async function load() {
    if (!user) {
      setLoading(false);
      return;
    }
    setLoading(true);
    setError("");
    try {
      const data = await orderService.getMyOrders({
        status: filter === "All Orders" ? undefined : filter,
        orderId: search.trim() || undefined,
        limit: 50
      });
      setOrders(data.orders);
    } catch (requestError) {
      setError(requestError.message || "Unable to load orders");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!authLoading) {
      load();
    }
  }, [filter, user, authLoading]);

  if (authLoading) {
    return <div className="loading-state">Loading orders...</div>;
  }

  if (!user) {
    return (
      <div className="container">
        <div className="alert alert-info">
          Please <Link to="/login">sign in</Link> to view your orders.
        </div>
      </div>
    );
  }

  async function cancelOrder(reason) {
    await orderService.cancelOrder(selected._id, reason);
    setSuccess("Order cancelled successfully");
    setSelected(null);
    await load();
  }

  return (
    <section className="orders-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">FreshCart</span>
          <h1>My Orders</h1>
        </div>
        <form className="order-search" onSubmit={event => { event.preventDefault(); load(); }}>
          <label htmlFor="order-search">Search order ID</label>
          <input id="order-search" value={search} onChange={event => setSearch(event.target.value)}
            placeholder="FCORD20260001" />
          <button type="submit" className="button button--primary">Search</button>
        </form>
      </div>

      <nav className="order-filters" aria-label="Order filters">
        {filters.map(item => (
          <button key={item} className={filter === item ? "filter-button filter-button--active" : "filter-button"}
            onClick={() => setFilter(item)}>{item}</button>
        ))}
      </nav>

      {success && <div className="success-message" role="status">{success}</div>}
      {loading && <div className="loading-state">Loading orders...</div>}
      {error && <div className="error-state" role="alert">{error}</div>}
      {!loading && !error && orders.length === 0 &&
        <div className="empty-state"><h2>No orders found</h2><p>Your matching orders will appear here.</p></div>}
      <div className="order-list">
        {!loading && orders.map(order => <OrderCard key={order._id} order={order} onCancel={setSelected} />)}
      </div>
      {selected && <CancelOrderModal orderId={selected.orderId} onCancel={cancelOrder} onClose={() => setSelected(null)} />}
    </section>
  );
}
