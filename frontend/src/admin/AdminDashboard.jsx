import { useState } from "react";
import { Icon } from "./common";
import Customers from "./Customers";
import Overview from "./Overview";
import Reports from "./Reports";
import "./admin.css";

const TABS = ["Overview", "Customers", "Reports"];

function savedTheme() {
  try {
    return localStorage.getItem("adm-theme") === "dark" ? "dark" : "light";
  } catch {
    return "light";
  }
}

export default function AdminDashboard() {
  const [view, setView] = useState({ tab: "Overview", activity: "all" });
  const [theme, setTheme] = useState(savedTheme);

  function toggleTheme() {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    try {
      localStorage.setItem("adm-theme", next);
    } catch {
      // storage blocked: the choice lasts until reload
    }
  }

  return (
    <div className="adm" data-theme={theme}>
      <aside className="adm-side">
        <div className="adm-logo"><span><Icon name="leaf" size={22} /></span>FreshCart</div>
        <nav>
          {TABS.map((tab) => (
            <button key={tab} aria-current={tab === view.tab ? "page" : undefined}
              onClick={() => setView({ tab, activity: "all" })}>
              <Icon name={tab} />{tab}
            </button>
          ))}
        </nav>
        <button className="adm-theme" onClick={toggleTheme}>{theme === "dark" ? "☀ Light mode" : "☾ Dark mode"}</button>
        <div className="adm-me"><span className="adm-avatar">AD</span><div><b>Admin</b><br />Store manager</div></div>
      </aside>
      <main>
        {view.tab === "Overview" && <Overview openCustomers={(activity) => setView({ tab: "Customers", activity })} />}
        {view.tab === "Customers" && <Customers initialActivity={view.activity} />}
        {view.tab === "Reports" && <Reports />}
      </main>
    </div>
  );
}
