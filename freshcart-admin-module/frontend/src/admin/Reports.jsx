import { useState } from "react";
import { downloadFile } from "./api";
import { AreaChart } from "./Charts";
import { PageHeader, Segmented, StatCard, Status, rupees, shortDate, useApi } from "./common";

export default function Reports() {
  const [period, setPeriod] = useState("daily");
  const [from, setFrom] = useState("");
  const [to, setTo] = useState("");
  const [exportError, setExportError] = useState("");
  const query = new URLSearchParams({ period, ...(from && { from }), ...(to && { to }) }).toString();
  const { data, error } = useApi(`/reports?${query}`);

  const name = (iso) =>
    period === "monthly"
      ? new Date(iso + "T00:00:00").toLocaleDateString("en-IN", { month: "short", year: "numeric" })
      : (period === "weekly" ? "Week of " : "") + shortDate(iso);

  async function exportCsv() {
    setExportError("");
    try {
      await downloadFile(`/reports/export?${query}`, `freshcart_${period}_report.csv`);
    } catch (e) {
      setExportError(e.message);
    }
  }

  return (
    <>
      <PageHeader title="Reports" note="Daily, weekly and monthly sales">
        <button className="adm-primary" onClick={exportCsv} disabled={!data}>↓ Download CSV</button>
      </PageHeader>
      <div className="adm-filters">
        <Segmented name="Report type" value={period} onChange={setPeriod}
          options={[["daily", "Daily"], ["weekly", "Weekly"], ["monthly", "Monthly"]]} />
        <label>From <input type="date" value={from} onChange={(e) => setFrom(e.target.value)} /></label>
        <label>To <input type="date" value={to} onChange={(e) => setTo(e.target.value)} /></label>
      </div>
      {exportError && <Status error={exportError} />}
      {!data ? <Status error={error} /> : (
        <>
          <div className="adm-grid adm-four">
            <StatCard hero title="Sales" value={rupees(data.totals.revenue)}>{data.from} to {data.to}</StatCard>
            <StatCard title="Orders" value={data.totals.orders}>{data.totals.cancelled} cancelled, not counted</StatCard>
            <StatCard title="Buying customers" value={data.totals.customers}>Ordered in this range</StatCard>
            <StatCard title="Average order value"
              value={rupees(data.totals.orders ? Math.round(data.totals.revenue / data.totals.orders) : 0)}>
              In this range
            </StatCard>
          </div>
          <section className="adm-card">
            <h2>Sales trend</h2>
            <AreaChart prefix="₹" format={rupees}
              data={data.rows.map((r) => ({
                key: r.period_start, label: name(r.period_start), value: r.revenue, detail: `${r.orders} orders`,
              }))} />
          </section>
          <section className="adm-card adm-scroll">
            <table>
              <thead>
                <tr><th>Period</th><th className="adm-num">Orders</th><th className="adm-num">Cancelled</th>
                  <th className="adm-num">Customers</th><th className="adm-num">Sales</th></tr>
              </thead>
              <tbody>
                {[...data.rows].reverse().map((r) => (
                  <tr key={r.period_start}>
                    <td>{name(r.period_start)}</td><td className="adm-num">{r.orders}</td>
                    <td className="adm-num">{r.cancelled}</td><td className="adm-num">{r.customers}</td>
                    <td className="adm-num">{rupees(r.revenue)}</td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <th>Total</th><th className="adm-num">{data.totals.orders}</th>
                  <th className="adm-num">{data.totals.cancelled}</th>
                  <th className="adm-num">{data.totals.customers}</th>
                  <th className="adm-num">{rupees(data.totals.revenue)}</th>
                </tr>
              </tfoot>
            </table>
          </section>
        </>
      )}
    </>
  );
}
