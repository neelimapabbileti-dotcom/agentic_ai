
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "https://agentic-ai-ej06.onrender.com/api",
});

// Attach authentication token to every protected request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("verity_token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

// Register
export async function register(email, password, name) {
  const { data } = await api.post("/auth/register", {
    email,
    password,
    name,
  });

  if (data.access_token) {
    localStorage.setItem("verity_token", data.access_token);
  }

  return data;
}

// Login
export async function login(email, password) {
  const { data } = await api.post("/auth/login", {
    email,
    password,
  });

  if (data.access_token) {
    localStorage.setItem("verity_token", data.access_token);
  }

  return data;
}

// Logout
export function logout() {
  localStorage.removeItem("verity_token");
}

// Verification history
export async function getHistory() {
  const { data } = await api.get("/verification/history");
  return data;
}

// Get individual report
export async function getReport(id) {
  const { data } = await api.get(
    `/verification/${encodeURIComponent(id)}`
  );
  return data;
}

// Delete report
export async function deleteReport(id) {
  await api.delete(`/verification/${encodeURIComponent(id)}`);
}

// Analyze content or URL
export async function analyze(kind, value) {
  const { data } = await api.post(
    `/analyze/${kind}`,
    kind === "url" ? { url: value } : { content: value }
  );

  return data;
}

// Dashboard statistics
export async function getStats() {
  const { data } = await api.get("/dashboard/stats");
  return data;
}

// Agent status
export async function getAgents() {
  const { data } = await api.get("/agents/status");
  return data;
}

// Backend health
export async function getHealth() {
  const { data } = await api.get("/health");
  return data;
}

export default api;
