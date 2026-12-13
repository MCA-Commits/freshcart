import { getAuthToken } from "../api/client";

function authHeader() {
  const token = getAuthToken();
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path) {
  const response = await fetch(`/api/admin${path}`, { headers: authHeader() });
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

export async function downloadFile(path, filename) {
  const blob = await (await request(path)).blob();
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}
