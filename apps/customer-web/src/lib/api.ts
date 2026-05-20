const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

export interface AuthTokens {
  access: string;
  refresh: string;
}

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

export interface MenuItem {
  id: string;
  name: string;
  description: string;
  price: number;
  image_url: string;
  is_available: boolean;
}

export interface MenuCategory {
  id: string;
  name: string;
  items: MenuItem[];
}

export interface Order {
  id: string;
  order_number: string;
  status: string;
  total_amount: number;
  vendor_name: string;
  created_at: string;
  payment_status?: string;
  items?: { name: string; quantity: number; line_total: number }[];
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

export function isLoggedIn() {
  return !!getTokens()?.access;
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const tokens = getTokens();
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  };
  if (tokens?.access) headers.Authorization = `Bearer ${tokens.access}`;

  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : JSON.stringify(err));
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export async function login(phone: string, password: string) {
  const tokens = await apiFetch<AuthTokens>("/auth/login/", {
    method: "POST",
    body: JSON.stringify({ phone, password }),
  });
  setTokens(tokens);
  return tokens;
}

export async function registerCustomer(data: {
  phone: string;
  password: string;
  email?: string;
  first_name?: string;
  last_name?: string;
}) {
  return apiFetch("/auth/register/customer/", { method: "POST", body: JSON.stringify(data) });
}

export async function fetchVendors() {
  const data = await apiFetch<{ results: Vendor[] } | Vendor[]>("/vendors/");
  return Array.isArray(data) ? data : data.results;
}

export async function fetchVendor(slug: string) {
  return apiFetch<Vendor>(`/vendors/${slug}/`);
}

export async function fetchMenu(slug: string): Promise<MenuCategory[]> {
  const data = await apiFetch<MenuCategory[] | { results: MenuCategory[] }>(
    `/vendors/${slug}/menu/`
  );
  return Array.isArray(data) ? data : data.results ?? [];
}

export async function createOrder(body: {
  vendor_id: string;
  address_id: string;
  items: { menu_item_id: string; quantity: number }[];
  payment_method?: string;
  customer_notes?: string;
}) {
  return apiFetch<Order>("/orders/", { method: "POST", body: JSON.stringify(body) });
}

export async function fetchOrderHistory() {
  const data = await apiFetch<{ results: Order[] } | Order[]>("/orders/history/");
  return Array.isArray(data) ? data : data.results;
}

type Address = { id: string; label: string; street: string; area: string; is_default: boolean };

export async function fetchAddresses(): Promise<Address[]> {
  const data = await apiFetch<Address[] | { results: Address[] }>("/addresses/");
  return Array.isArray(data) ? data : data.results;
}

export async function fetchOrder(id: string) {
  return apiFetch<Order>(`/orders/${id}/`);
}

export async function initializePayment(orderId: string, provider: "paystack" | "flutterwave" = "paystack") {
  return apiFetch<{ authorization_url: string; reference: string; provider: string }>(
    "/payments/initialize/",
    { method: "POST", body: JSON.stringify({ order_id: orderId, provider }) }
  );
}

export async function registerPushToken(token: string) {
  return apiFetch("/devices/register/", {
    method: "POST",
    body: JSON.stringify({ token, platform: "web" }),
  });
}

export async function createAddress(body: {
  label: string;
  street: string;
  area: string;
  city?: string;
  is_default?: boolean;
}): Promise<Address> {
  return apiFetch<Address>("/addresses/", { method: "POST", body: JSON.stringify(body) });
}
