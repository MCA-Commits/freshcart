import { getAuthToken } from "../api/client";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

function authHeader() {
  const token = getAuthToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path, options = {}) {
  const headers = {
    ...authHeader(),
    ...(options.body ? { "Content-Type": "application/json" } : {}),
    ...(options.headers || {}),
  };
  const response = await fetch(`${API_BASE}/admin${path}`, { ...options, headers });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const msg =
      typeof body.detail === "string"
        ? body.detail
        : typeof body.message === "string"
          ? body.message
          : `Request failed (${response.status})`;
    throw new Error(msg);
  }
  return response;
}

export const getJson = (path) => request(path).then((r) => r.json());
export const postJson = (path, payload) =>
  request(path, { method: "POST", body: JSON.stringify(payload) }).then((r) => r.json());

export async function downloadFile(path, filename) {
  const blob = await (await request(path)).blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
