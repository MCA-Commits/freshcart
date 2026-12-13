export default function OrderStatusBadge({ status }) {
  const key = status?.toLowerCase().replaceAll(" ", "-") || "pending";
  return <span className={`order-status order-status--${key}`}>{status}</span>;
}
