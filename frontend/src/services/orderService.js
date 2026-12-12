import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000/api"
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("freshcart_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export const orderService = {
  getMyOrders: (params) => api.get("/orders/my-orders", { params }).then(response => response.data),
  getOrder: (id) => api.get(`/orders/${id}`).then(response => response.data),
  trackOrder: (id) => api.get(`/orders/${id}/track`).then(response => response.data),
  cancelOrder: (id, reason) => api.patch(`/orders/${id}/cancel`, { reason }).then(response => response.data),
  updateStatus: (id, status, description) =>
    api.patch(`/orders/${id}/status`, { status, description }).then(response => response.data)
};
