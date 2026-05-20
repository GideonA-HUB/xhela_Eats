const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export interface AuthTokens {
  access: string;
  refresh: string;
}

function getTokens(): AuthTokens | null {
  const raw = localStorage.getItem("dexirush_tokens");
  return raw ? JSON.parse(raw) : null;
}

export function setTokens(tokens: AuthTokens) {
  localStorage.setItem("dexirush_tokens", JSON.stringify(tokens));
}

export function clearTokens() {
  localStorage.removeItem("dexirush_tokens");
}

export async function apiFetch<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const tokens = getTokens();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (tokens?.access) {
    headers.Authorization = `Bearer ${tokens.access}`;
  }

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401 && tokens?.refresh) {
    const refreshed = await fetch(`${API_BASE}/auth/refresh/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ refresh: tokens.refresh }),
    });
    if (refreshed.ok) {
      const data = await refreshed.json();
      setTokens({ access: data.access, refresh: tokens.refresh });
      headers.Authorization = `Bearer ${data.access}`;
      const retry = await fetch(`${API_BASE}${path}`, { ...options, headers });
      if (!retry.ok) throw new Error(await retry.text());
      return retry.json();
    }
    clearTokens();
  }

  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || JSON.stringify(err));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export const authApi = {
  login: (phone: string, password: string) =>
    apiFetch<AuthTokens>("/auth/login/", {
      method: "POST",
      body: JSON.stringify({ phone, password }),
    }),
  register: (data: Record<string, string>) =>
    apiFetch<{ user_id: string }>("/auth/register/customer/", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  me: () => apiFetch<Record<string, unknown>>("/auth/me/"),
};

export const vendorApi = {
  list: (params?: string) =>
    apiFetch<{ results: Vendor[] }>(`/vendors/${params ? `?${params}` : ""}`),
  get: (slug: string) => apiFetch<Vendor>(`/vendors/${slug}/`),
  menu: (slug: string) => apiFetch<MenuCategory[]>(`/vendors/${slug}/menu/`),
};

export const orderApi = {
  create: (data: unknown) =>
    apiFetch<Order>("/orders/", { method: "POST", body: JSON.stringify(data) }),
  history: () => apiFetch<{ results: Order[] }>("/orders/history/"),
};

export interface Vendor {
  id: string;
  name: string;
  slug: string;
  description: string;
  logo_url: string;
  area: string;
  average_rating: string;
  estimated_prep_minutes: number;
  category_name: string;
}

export interface MenuCategory {
  id: string;
  name: string;
  items: MenuItem[];
}

export interface MenuItem {
  id: string;
  name: string;
  description: string;
  price: number;
  image_url: string;
  is_available: boolean;
}

export interface Order {
  id: string;
  order_number: string;
  status: string;
  total_amount: number;
  vendor_name: string;
  created_at: string;
}
