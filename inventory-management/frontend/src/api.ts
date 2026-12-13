import type { Category, Product, ProductPayload, StockMovement } from "./types";

const API_URL = (import.meta.env.VITE_INVENTORY_API_URL || "http://localhost:8000").replace(/\/$/, "");
const ROOT = `${API_URL}/api/inventory`;

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body) headers.set("Content-Type", "application/json");

  const response = await fetch(`${ROOT}${path}`, { ...init, headers });
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as { detail?: string } | null;
    throw new Error(body?.detail || `Request failed (${response.status})`);
  }
  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export const inventoryApi = {
  products: () => request<Product[]>("/products"),
  categories: () => request<Category[]>("/categories"),
  lowStock: () => request<Product[]>("/stock/alerts"),
  expiring: () => request<Product[]>("/expiry?days=30"),
  history: () => request<StockMovement[]>("/stock/history?limit=100"),
  createProduct: (payload: ProductPayload) =>
    request<Product>("/products", { method: "POST", body: JSON.stringify(payload) }),
  updateProduct: (id: string, payload: Partial<ProductPayload>) =>
    request<Product>(`/products/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  archiveProduct: (id: string) => request<void>(`/products/${id}`, { method: "DELETE" }),
  adjustStock: (id: string, quantity_change: number, reason: string) =>
    request<Product>(`/products/${id}/stock`, {
      method: "PATCH",
      body: JSON.stringify({ quantity_change, reason }),
    }),
  createCategory: (name: string, description: string) =>
    request<Category>("/categories", {
      method: "POST",
      body: JSON.stringify({ name, description }),
    }),
  updateCategory: (id: string, name: string, description: string) =>
    request<Category>(`/categories/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ name, description }),
    }),
  deleteCategory: (id: string) =>
    request<void>(`/categories/${id}`, { method: "DELETE" }),
};
