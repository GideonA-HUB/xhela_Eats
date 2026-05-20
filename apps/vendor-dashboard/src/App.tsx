import { FormEvent, useCallback, useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

interface Order {
  id: string;
  order_number: string;
  status: string;
  total_amount: number;
  customer_notes: string;
  items: { name: string; quantity: number }[];
}

function getToken() {
  return localStorage.getItem("vendor_token");
}

async function api(path: string, options: RequestInit = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${getToken()}`,
      ...(options.headers as object),
    },
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || res.statusText);
  return res.json();
}

export default function App() {
  const [phone, setPhone] = useState("08012345001");
  const [password, setPassword] = useState("vendor12345");
  const [orders, setOrders] = useState<Order[]>([]);
  const [error, setError] = useState("");

  const loadOrders = useCallback(() => {
    api("/vendor/orders/")
      .then((d: { results?: Order[] } | Order[]) => setOrders(Array.isArray(d) ? d : d.results || []))
      .catch((e) => setError(e.message));
  }, []);

  useEffect(() => {
    if (getToken()) loadOrders();
    const t = setInterval(() => {
      if (getToken()) loadOrders();
    }, 15000);
    return () => clearInterval(t);
  }, [loadOrders]);

  async function login(e: FormEvent) {
    e.preventDefault();
    setError("");
    try {
      const res = await fetch(`${API}/auth/login/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ phone, password }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Login failed");
      localStorage.setItem("vendor_token", data.access);
      loadOrders();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    }
  }

  async function setStatus(id: string, status: string) {
    await api(`/vendor/orders/${id}/status/`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    loadOrders();
  }

  if (!getToken()) {
    return (
      <form onSubmit={login} className="max-w-sm mx-auto p-8 space-y-4">
        <h1 className="text-2xl font-bold text-[#f5b800]">DexiRush Vendor</h1>
        <input className="w-full border p-2 rounded" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <input type="password" className="w-full border p-2 rounded" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button type="submit" className="w-full bg-[#f5b800] font-bold py-2 rounded">Sign in</button>
      </form>
    );
  }

  return (
    <div className="max-w-2xl mx-auto p-4">
      <header className="flex justify-between items-center mb-6">
        <h1 className="text-xl font-bold">Incoming orders</h1>
        <button type="button" onClick={loadOrders} className="text-sm underline">
          Refresh
        </button>
      </header>
      {error && <p className="text-red-800 mb-2">{error}</p>}
      {orders.map((o) => (
        <article key={o.id} className="bg-white rounded-xl shadow p-4 mb-4 border border-[#f5b800]/30">
          <div className="flex justify-between mb-2">
            <strong>#{o.order_number}</strong>
            <span className="text-sm uppercase bg-[#f5b800]/30 px-2 rounded">{o.status}</span>
          </div>
          <ul className="text-sm mb-2">
            {o.items?.map((i) => (
              <li key={i.name}>
                {i.quantity}x {i.name}
              </li>
            ))}
          </ul>
          <p className="font-bold mb-3">₦{o.total_amount.toLocaleString()}</p>
          <div className="flex flex-wrap gap-2">
            {o.status === "pending" && (
              <>
                <button type="button" className="bg-green-600 text-white px-3 py-1 rounded text-sm" onClick={() => setStatus(o.id, "accepted")}>
                  Accept
                </button>
                <button type="button" className="bg-rust text-white px-3 py-1 rounded text-sm" onClick={() => setStatus(o.id, "cancelled")}>
                  Reject
                </button>
              </>
            )}
            {o.status === "accepted" && (
              <button type="button" className="bg-[#f5b800] px-3 py-1 rounded text-sm" onClick={() => setStatus(o.id, "preparing")}>
                Preparing
              </button>
            )}
            {o.status === "preparing" && (
              <button type="button" className="bg-[#f5b800] px-3 py-1 rounded text-sm" onClick={() => setStatus(o.id, "ready_for_pickup")}>
                Ready for pickup
              </button>
            )}
          </div>
        </article>
      ))}
      {!orders.length && <p className="text-center text-gray-500">No orders yet.</p>}
    </div>
  );
}
