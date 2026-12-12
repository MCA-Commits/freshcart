import { useState } from "react";

function niceMax(value) {
  if (value <= 0) return 1;
  const step = 10 ** Math.floor(Math.log10(value));
  return [1, 2, 2.5, 5, 10].map((m) => m * step).find((m) => m >= value);
}

const compact = (n) => new Intl.NumberFormat("en", { notation: "compact", maximumFractionDigits: 2 }).format(n);

/** Line with soft fill and a hover readout. data: [{ key, label, value, detail }] */
export function AreaChart({ data, format, prefix = "" }) {
  const [hover, setHover] = useState(null);
  const max = niceMax(Math.max(...data.map((d) => d.value)));
  const x = (i) => (data.length > 1 ? (i / (data.length - 1)) * 100 : 50);
  const y = (v) => 100 - (v / max) * 100;
  const line = data.map((d, i) => `${i ? "L" : "M"}${x(i)} ${y(d.value)}`).join("");
  const peak = data.reduce((best, d, i) => (d.value > data[best].value ? i : best), 0);
  const at = hover ?? peak;
  const d = data[at];
  const every = Math.max(1, Math.ceil((data.length - 1) / 4));

  function move(event) {
    const box = event.currentTarget.getBoundingClientRect();
    const share = Math.min(1, Math.max(0, (event.clientX - box.left) / box.width));
    setHover(Math.round(share * (data.length - 1)));
  }
  function key(event) {
    const step = { ArrowLeft: -1, ArrowRight: 1 }[event.key];
    if (!step) return;
    event.preventDefault();
    setHover(Math.min(data.length - 1, Math.max(0, at + step)));
  }

  return (
    <>
      <p className="adm-readout" aria-live="polite">
        <span className="adm-muted">{hover === null ? "Peak · " : ""}{d.label}</span>
        <b>{format(d.value)}</b>
        <span className="adm-muted">{d.detail}</span>
      </p>
      <div className="adm-chart">
        <div className="adm-yaxis">
          {[1, 0.75, 0.5, 0.25, 0].map((f) => <span key={f}>{prefix}{compact(max * f)}</span>)}
        </div>
        <div className="adm-area" tabIndex={0} aria-label="Trend chart. Use left and right arrow keys."
          onPointerMove={move} onPointerLeave={() => setHover(null)} onKeyDown={key}>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none">
            <defs>
              <linearGradient id="adm-fill" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor="var(--adm-accent)" stopOpacity=".32" />
                <stop offset="1" stopColor="var(--adm-accent)" stopOpacity="0" />
              </linearGradient>
            </defs>
            <path d={`${line}L${x(data.length - 1)} 100L${x(0)} 100Z`} fill="url(#adm-fill)" />
            <path className="adm-line" d={line} vectorEffect="non-scaling-stroke" />
          </svg>
          {hover !== null && <span className="adm-cross" style={{ left: `${x(at)}%` }} />}
          <span className="adm-dot" style={{ left: `${x(at)}%`, top: `${y(d.value)}%` }} />
        </div>
        <div className="adm-xaxis">
          {data.map((p, i) =>
            i % every === 0 && (i === 0 || data.length - 1 - i >= every / 2) || i === data.length - 1
              ? <em key={p.key} style={{ left: `${x(i)}%`, translate: `${-x(i)}%` }}>{p.label}</em>
              : null)}
        </div>
      </div>
    </>
  );
}

/** parts: [{ name, value, color }] */
export function Donut({ parts }) {
  const total = parts.reduce((sum, p) => sum + p.value, 0);
  let offset = 0;
  return (
    <>
      <div className="adm-donut">
        <svg viewBox="0 0 42 42" aria-hidden="true">
          <circle cx="21" cy="21" r="15.915" className="adm-ring" />
          {parts.filter((p) => p.value > 0).map((p) => {
            const share = (p.value / total) * 100;
            const gap = share < 100 ? Math.min(0.6, share / 2) : 0;
            const circle = (
              <circle key={p.name} cx="21" cy="21" r="15.915" fill="none" stroke={p.color} strokeWidth="5"
                strokeDasharray={`${share - gap} ${100 - share + gap}`} strokeDashoffset={25 - offset} />
            );
            offset += share;
            return circle;
          })}
        </svg>
        <div><strong>{total}</strong><span className="adm-muted">orders</span></div>
      </div>
      {parts.map((p) => (
        <div className="adm-legend" key={p.name}>
          <i style={{ background: p.color }} />{p.name}
          <b>{p.value}</b>
          <span className="adm-muted">{total ? Math.round((p.value / total) * 100) : 0}%</span>
        </div>
      ))}
    </>
  );
}

/** Label, value and a progress bar. */
export function Meter({ name, value, max, note }) {
  return (
    <div className="adm-meter">
      <div><span>{name}</span><b>{value}</b></div>
      <span className="adm-track"><span style={{ width: `${max ? (value / max) * 100 : 0}%` }} /></span>
      {note && <small className="adm-muted">{note}</small>}
    </div>
  );
}
