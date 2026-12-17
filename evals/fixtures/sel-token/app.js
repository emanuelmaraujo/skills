const API = "/api";
export async function login(email, password) {
  const r = await fetch(`${API}/login`, { method: "POST", body: JSON.stringify({ email, password }) });
  const { token } = await r.json();
  localStorage.setItem("token", token);
}
export const authHeader = () => ({ Authorization: `Bearer ${localStorage.getItem("token")}` });
