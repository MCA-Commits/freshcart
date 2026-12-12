import { useState } from "react";

export default function CancelOrderModal({ orderId, onCancel, onClose }) {
  const [reason, setReason] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setSubmitting(true);
    setError("");
    try {
      await onCancel(reason);
      onClose();
    } catch (requestError) {
      setError(requestError.response?.data?.message || "Unable to cancel order");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={onClose}>
      <section className="cancel-modal" role="dialog" aria-modal="true" aria-labelledby="cancel-title"
        onMouseDown={event => event.stopPropagation()}>
        <h2 id="cancel-title">Cancel order {orderId}?</h2>
        <form onSubmit={submit}>
          <label htmlFor="cancel-reason">Cancellation reason</label>
          <textarea id="cancel-reason" value={reason} onChange={event => setReason(event.target.value)}
            minLength="3" maxLength="500" required />
          {error && <p className="form-error" role="alert">{error}</p>}
          <div className="modal-actions">
            <button type="button" className="button button--secondary" onClick={onClose}>Keep order</button>
            <button type="submit" className="button button--danger" disabled={submitting}>
              {submitting ? "Cancelling..." : "Cancel order"}
            </button>
          </div>
        </form>
      </section>
    </div>
  );
}
