import { Routes, Route, Navigate } from "react-router-dom";
import MyOrders from "./pages/MyOrders";
import OrderDetails from "./pages/OrderDetails";
import OrderTracking from "./pages/OrderTracking";

export default function App() {
  return (
    <main className="freshcart-orders">
      <Routes>
        <Route path="/" element={<Navigate to="/orders" replace />} />
        <Route path="/orders" element={<MyOrders />} />
        <Route path="/orders/:id" element={<OrderDetails />} />
        <Route path="/orders/:id/track" element={<OrderTracking />} />
      </Routes>
    </main>
  );
}
