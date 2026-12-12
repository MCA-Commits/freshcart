// Standalone preview only. In the team app, render <AdminDashboard /> on your /admin route instead.
import { createRoot } from "react-dom/client";
import AdminDashboard from "./admin/AdminDashboard";

createRoot(document.getElementById("root")).render(<AdminDashboard />);
