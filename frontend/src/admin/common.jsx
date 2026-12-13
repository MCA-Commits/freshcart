import { useEffect, useState } from "react";
import { getJson } from "./api";

/** Loads a path; with refreshMs it reloads quietly, keeping the old figures on screen. */
export function useApi(path, refreshMs) {
  const [state, setState] = useState({ path: null, data: null, error: null });
  useEffect(() => {
    let current = true; // ignore replies that arrive after the path changed
    const load = () =>
      getJson(path).then(
        (data) => current && setState({ path, data, error: null, at: new Date() }),
        (e) => current && setState((old) => ({ path, data: old.path === path ? old.data : null, error: e.message, at: old.at })),
      );
    load();
    const timer = refreshMs ? setInterval(load, refreshMs) : null;
    return () => { current = false; clearInterval(timer); };
  }, [path, refreshMs]);
  return state.path === path ? state : { data: null, error: null };
}

export function Status({ error }) {
  return error
    ? <p className="adm-error" role="alert">{error}</p>
    : <p className="adm-muted">Loading…</p>;
}

export const rupees = (n) => "₹" + Number(n).toLocaleString("en-IN", { maximumFractionDigits: 2 });
export const shortDate = (iso) =>
  new Date(iso + "T00:00:00").toLocaleDateString("en-IN", { day: "numeric", month: "short" });
export const label = (s) => s.replaceAll("_", " ");

export function PageHeader({ title, note, children }) {
  return (
    <header className="adm-header">
      <div><h1>{title}</h1><p className="adm-muted">{note}</p></div>
      <div className="adm-actions">{children}</div>
    </header>
  );
}

export function Segmented({ options, value, onChange, name }) {
  return (
    <div className="adm-seg" role="group" aria-label={name}>
      {options.map(([v, text]) => (
        <button key={v} aria-pressed={v === value} onClick={() => onChange(v)}>{text}</button>
      ))}
    </div>
  );
}

export function StatCard({ title, value, children, hero, onClick, pressed }) {
  const Tag = onClick ? "button" : "div";
  return (
    <Tag className={`adm-card adm-stat${hero ? " adm-hero" : ""}`} onClick={onClick} aria-pressed={pressed}>
      <span className="adm-muted">{title}</span>
      <strong>{value}</strong>
      <small className="adm-muted">{children}</small>
    </Tag>
  );
}

const ICONS = {
  Overview: "M3 3h8v8H3zM13 3h8v5h-8zM13 10h8v11h-8zM3 13h8v8H3z",
  Customers: "M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm0 2c-4 0-7 2-7 5v2h14v-2c0-3-3-5-7-5zm8-2a3 3 0 1 0-1-5.8A6 6 0 0 1 16 10.800zm1 2.1c2.4.6 4 2.400 4 4.900v2h-3v-2c0-2-.4-3.600-1-4.900z",
  Reports: "M5 3h10l4 4v14H5zm3 9v6h2v-6zm3-3v9h2V9zm3 5v4h2v-4z",
  leaf: "M20 4C10 4 4 9 4 16c0 1.500.3 2.800.8 4C7 14 11 11 16 10c-4 2-7 5-8.500 10.500 1 .3 2 .5 3 .5C17 21 20 14 20 4z",
};
export const Icon = ({ name, size = 18 }) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d={ICONS[name]} /></svg>
);
