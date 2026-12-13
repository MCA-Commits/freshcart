// Member 1's login should save the JWT as localStorage "token" (agree the key name with them).
function authHeader() {
  let token = null;
  try {
    token = localStorage.getItem("token");
  } catch {
    // storage blocked: fall through
  }
  if (import.meta.env.DEV && import.meta.env.VITE_DEV_TOKEN) token = import.meta.env.VITE_DEV_TOKEN;
  return token ? { Authorization: `Bearer ${token}` } : {};
}

async function request(path) {
  const response = await fetch(`/api/admin${path}`, { headers: authHeader() });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(typeof body.detail === "string" ? body.detail : `Request failed (${response.status})`);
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
