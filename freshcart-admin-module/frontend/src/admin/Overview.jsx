import { useState } from "react";
import { downloadFile } from "./api";
import { AreaChart, Donut, Meter } from "./Charts";
import { PageHeader, Segmented, StatCard, Status, label, rupees, shortDate, useApi } from "./common";

const REFRESH_MS = 60000;

function Trend({ now, before, days }) {
  if (!before) return <>No sales in the previous {days} days</>;
  const change = Math.round(((now - before) / before) * 100);
  return (
    <>
      <span className={`adm-chip${change < 0 ? " adm-down" : ""}`}>{change < 0 ? "▼" : "▲"} {Math.abs(change)}%</span>
      vs previous {days} days
    </>
  );
}

export default function Overview({ openCustomers }) {
  const [days, setDays] = useState(30);
  const [metric, setMetric] = useState("revenue");
  const [exportError, setExportError] = useState("");
  const { data, error, at } = useApi(`/dashboard?days=${days}`, REFRESH_MS);

  async function exportCsv() {
    setExportError("");
    try {
      await downloadFile(`/reports/export?period=daily&from=${data.from}&to=${data.to}`,
        `freshcart_last_${days}_days.csv`);
    } catch (e) {
      setExportError(e.message);
    }
  }

  const today = new Date().toLocaleDateString("en-IN",
    { weekday: "long", day: "numeric", month: "long", year: "numeric" });
  const note = at ? `${today} · updated ${at.toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" })}` : today;

  let body = <Status error={error} />;
  if (data) {
    const { overview: o, current, previous } = data;
    const count = (name) => data.status.find((s) => s.status === name)?.count ?? 0;
    const all = data.status.reduce((sum, s) => sum + s.count, 0);
    const segments = data.segments;
    const customers = segments.active + segments.inactive + segments.no_orders;
    const topMax = Math.max(1, ...data.top_products.map((p) => p.quantity));
    body = (
      <>
        <div className="adm-grid adm-four">
          <StatCard hero title={`Sales, last ${data.days} days`} value={rupees(current.revenue)}>
            <Trend now={current.revenue} before={previous.revenue} days={data.days} />
          </StatCard>
          <StatCard title={`Orders, last ${data.days} days`} value={current.orders}>
            <Trend now={current.orders} before={previous.orders} days={data.days} />
          </StatCard>
          <StatCard title="Total customers" value={o.total_customers}>
            <span className="adm-chip">+{o.new_customers_30d}</span>joined in last 30 days
          </StatCard>
          <StatCard title="Today's sales" value={rupees(o.revenue_today)}>
            {o.orders_today} orders · average order {rupees(o.average_order_value)}
          </StatCard>
        </div>

        <div className="adm-grid adm-wide">
          <section className="adm-card">
            <div className="adm-cardhead">
              <h2>{metric === "revenue" ? "Sales" : "Order"} trend</h2>
              <Segmented name="Chart value" value={metric} onChange={setMetric}
                options={[["revenue", "Sales"], ["orders", "Orders"]]} />
            </div>
            <AreaChart prefix={metric === "revenue" ? "₹" : ""}
              format={metric === "revenue" ? rupees : (n) => `${n} orders`}
              data={data.series.map((r) => ({
                key: r.period_start, label: shortDate(r.period_start), value: r[metric],
                detail: metric === "revenue" ? `${r.orders} orders` : rupees(r.revenue),
              }))} />
          </section>
          <section className="adm-card">
            <h2>Order status <small className="adm-muted">all time</small></h2>
            <Donut parts={[
              { name: "Delivered", value: count("delivered"), color: "var(--adm-accent)" },
              { name: "In progress", value: all - count("delivered") - count("cancelled"), color: "var(--adm-warn)" },
              { name: "Cancelled", value: count("cancelled"), color: "var(--adm-bad)" },
            ]} />
          </section>
        </div>

        <div className="adm-grid adm-three">
          <section className="adm-card">
            <h2>Top products <small className="adm-muted">units, all time</small></h2>
            {data.top_products.map((p) => <Meter key={p.name} name={p.name} value={p.quantity} max={topMax} />)}
            {!data.top_products.length && <p className="adm-muted">No orders yet.</p>}
          </section>
          <section className="adm-card adm-scroll">
            <h2>Recent orders</h2>
            <table>
              <thead><tr><th>Order</th><th>Customer</th><th>Status</th><th className="adm-num">Amount</th></tr></thead>
              <tbody>
                {data.recent_orders.map((r) => (
                  <tr key={r.id}>
                    <td>#{r.id}</td><td>{r.customer}</td>
                    <td><span className={`adm-tag adm-${r.status}`}>{label(r.status)}</span></td>
                    <td className="adm-num">{rupees(r.total)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </section>
          <section className="adm-card">
            <h2>Customer activity</h2>
            {[["active", "Active", "Ordered in the last 30 days"], ["inactive", "Inactive", "No order for 30+ days"],
              ["no_orders", "Never ordered", "Signed up only"]].map(([key, name, hint]) => (
              <button className="adm-plain" key={key} onClick={() => openCustomers(key)}>
                <Meter name={name} value={segments[key]} max={customers} note={hint} />
              </button>
            ))}
          </section>
        </div>
      </>
    );
  }

  return (
    <>
      <PageHeader title="Dashboard overview" note={note}>
        <Segmented name="Period" value={days} onChange={setDays} options={[[7, "7 days"], [30, "30 days"], [90, "90 days"]]} />
        <button className="adm-primary" onClick={exportCsv} disabled={!data}>↓ Download report</button>
      </PageHeader>
      {(exportError || (data && error)) && <Status error={exportError || error} />}
      {body}
    </>
  );
}
