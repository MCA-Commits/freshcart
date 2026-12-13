const stages = ["Order Placed", "Order Confirmed", "Packed", "Out for Delivery", "Delivered"];
const statuses = ["Pending", "Confirmed", "Packed", "Out for Delivery", "Delivered"];

export default function OrderTrackingTimeline({ currentStatus, statusHistory }) {
  const currentIndex = currentStatus === "Cancelled" ? -1 : statuses.indexOf(currentStatus);
  const historyByStatus = new Map(statusHistory.map(entry => [entry.status, entry]));

  return (
    <ol className="tracking-timeline">
      {stages.map((label, index) => {
        const backendStatus = index === 0 ? "Pending" : statuses[index];
        const completed = currentStatus !== "Cancelled" && index <= currentIndex;
        const entry = backendStatus === "Pending"
          ? statusHistory.find(item => item.status === "Pending")
          : historyByStatus.get(backendStatus);
        return (
          <li key={label} className={completed ? "tracking-step tracking-step--completed" : "tracking-step"}>
            <span className="tracking-marker" aria-hidden="true">{completed ? "✓" : index + 1}</span>
            <div>
              <strong>{label}</strong>
              {entry && <time dateTime={entry.updatedAt}>{new Date(entry.updatedAt).toLocaleString()}</time>}
              {!entry && !completed && <span className="pending-label">Pending</span>}
            </div>
          </li>
        );
      })}
    </ol>
  );
}
