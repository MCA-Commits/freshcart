import { getAuthToken } from "../api/client";

const ROOT = `${import.meta.env.VITE_API_BASE_URL || "/api"}/inventory`;

async function request(path, init = {}) {
  const headers = new Headers(init.headers);
  const token = getAuthToken();
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (init.body) headers.set("Content-Type", "application/json");

  const response = await fetch(`${ROOT}${path}`, { ...init, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    throw new Error(body?.detail || body?.message || `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined;
  return response.json();
}

export const inventoryApi = {
  products: () => request("/products"),
  categories: () => request("/categories"),
  lowStock: () => request("/stock/alerts"),
  expiring: () => request("/expiry?days=30"),
  history: () => request("/stock/history?limit=100"),
  createProduct: (payload) =>
    request("/products", { method: "POST", body: JSON.stringify(payload) }),
  updateProduct: (id, payload) =>
    request(`/products/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  archiveProduct: (id) => request(`/products/${id}`, { method: "DELETE" }),
  adjustStock: (id, quantity_change, reason) =>
    request(`/products/${id}/stock`, {
      method: "PATCH",
      body: JSON.stringify({ quantity_change, reason }),
    }),
  createCategory: (name, description) =>
    request("/categories", {
      method: "POST",
      body: JSON.stringify({ name, description }),
    }),
  updateCategory: (id, name, description) =>
    request(`/categories/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ name, description }),
    }),
  deleteCategory: (id) => request(`/categories/${id}`, { method: "DELETE" }),
};
