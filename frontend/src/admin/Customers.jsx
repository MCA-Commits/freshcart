import { useState } from "react";
import { postJson } from "./api";
import { PageHeader, StatCard, Status, label, rupees, useApi } from "./common";

const SIZE = 10;
const initials = (name) => name.replace(/\(.*?\)/g, "").trim().split(/\s+/).slice(0, 2).map((w) => w[0]).join("").toUpperCase();

function Detail({ id, onClose }) {
  const { data: c, error } = useApi(`/customers/${id}`);
  return (
    <aside className="adm-drawer" aria-label="Customer details">
      <button className="adm-close" onClick={onClose}>Close</button>
      {!c ? <Status error={error} /> : (
        <>
          <h3>{c.name}</h3>
          <p>{c.email}{c.phone ? ` · ${c.phone}` : ""}</p>
          <p className="adm-muted">
            Joined {c.joined} · {c.order_count} orders · {rupees(c.total_spent)} spent · {label(c.activity)}
          </p>
          <div className="adm-scroll">
            <table>
              <thead><tr><th>Order</th><th>Date</th><th>Status</th><th className="adm-num">Total</th></tr></thead>
              <tbody>
                {c.recent_orders.map((o) => (
                  <tr key={o.id}>
                    <td>#{o.id}</td><td>{o.date}</td><td>{label(o.status)}</td>
                    <td className="adm-num">{rupees(o.total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </aside>
  );
}

function CreateAdminDrawer({ onClose }) {
  const [form, setForm] = useState({ name: "", email: "", phone: "", password: "" });
  const [statusMsg, setStatusMsg] = useState({ type: "", text: "" });
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setStatusMsg({ type: "", text: "" });
    setBusy(true);
    try {
      const res = await postJson("/admins", form);
      setStatusMsg({ type: "ok", text: `Admin account created for ${res.admin.email}.` });
      setForm({ name: "", email: "", phone: "", password: "" });
    } catch (err) {
      setStatusMsg({ type: "err", text: err.message });
    } finally {
      setBusy(false);
    }
  }

  return (
    <aside className="adm-drawer" aria-label="Create admin account">
      <button className="adm-close" onClick={onClose}>Close</button>
      <h3>Create Admin Account</h3>
      <p className="adm-muted">Grant store administrator and inventory access to a team member.</p>
      {statusMsg.type === "err" && <p className="adm-error">{statusMsg.text}</p>}
      {statusMsg.type === "ok" && <p className="adm-tag">{statusMsg.text}</p>}
      <form onSubmit={submit} style={{ display: "grid", gap: "12px", marginTop: "16px" }}>
        <label style={{ display: "grid", gap: "4px" }}>
          <span>Full name *</span>
          <input required value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        </label>
        <label style={{ display: "grid", gap: "4px" }}>
          <span>Email *</span>
          <input type="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
        </label>
        <label style={{ display: "grid", gap: "4px" }}>
          <span>Mobile (10 digits)</span>
          <input maxLength={10} value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        </label>
        <label style={{ display: "grid", gap: "4px" }}>
          <span>Password *</span>
          <input type="password" minLength={8} required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
        </label>
        <button type="submit" className="adm-primary" disabled={busy}>
          {busy ? "Creating…" : "Create Admin"}
        </button>
      </form>
    </aside>
  );
}

export default function Customers({ initialActivity = "all" }) {
  const [search, setSearch] = useState("");
  const [activity, setActivity] = useState(initialActivity);
  const [page, setPage] = useState(1);
  const [selected, setSelected] = useState(null);
  const [creatingAdmin, setCreatingAdmin] = useState(false);
  const { data, error } = useApi(
    `/customers?search=${encodeURIComponent(search)}&activity=${activity}&page=${page}&size=${SIZE}`);
  const totals = useApi("/dashboard?days=7").data?.segments;
  const pages = data ? Math.max(1, Math.ceil(data.total / SIZE)) : 1;

  return (
    <>
      <PageHeader title="Customers" note="Search, filter and open any customer">
        <button className="adm-primary" onClick={() => setCreatingAdmin(true)}>+ Create admin</button>
      </PageHeader>
      {creatingAdmin && <CreateAdminDrawer onClose={() => setCreatingAdmin(false)} />}
      <div className="adm-grid adm-four">
        {[["all", "All customers", totals && totals.active + totals.inactive + totals.no_orders, "Registered"],
          ["active", "Active", totals?.active, "Ordered in 30 days"],
          ["inactive", "Inactive", totals?.inactive, "No order for 30+ days"],
          ["no_orders", "Never ordered", totals?.no_orders, "Signed up only"]].map(([key, title, value, hint]) => (
          <StatCard key={key} title={title} value={value ?? "…"} pressed={activity === key}
            onClick={() => { setActivity(key); setPage(1); }}>{hint}</StatCard>
        ))}
      </div>
      <div className="adm-filters">
        <input type="search" placeholder="Search name, email or phone" aria-label="Search customers"
          maxLength={100} value={search} onChange={(e) => { setSearch(e.target.value); setPage(1); }} />
      </div>
      {selected && <Detail id={selected} onClose={() => setSelected(null)} />}
      {!data ? <Status error={error} /> : (
        <section className="adm-card">
          <div className="adm-scroll">
            <table>
              <thead>
                <tr><th>Name</th><th>Email</th><th>Activity</th><th>Last order</th>
                  <th className="adm-num">Orders</th><th className="adm-num">Spent</th></tr>
              </thead>
              <tbody>
                {data.items.map((c) => (
                  <tr key={c.id}>
                    <td>
                      <span className="adm-avatar">{initials(c.name)}</span>
                      <button className="adm-link" onClick={() => setSelected(c.id)}>{c.name}</button>
                    </td>
                    <td>{c.email}</td>
                    <td><span className={`adm-tag adm-${c.activity}`}>{label(c.activity)}</span></td>
                    <td>{c.last_order ?? "—"}</td>
                    <td className="adm-num">{c.order_count}</td>
                    <td className="adm-num">{rupees(c.total_spent)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {data.total === 0 && <p className="adm-muted">No customers match.</p>}
          <div className="adm-pager">
            <button disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
            <span>Page {page} of {pages} · {data.total} customers</span>
            <button disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button>
          </div>
        </section>
      )}
    </>
  );
}
