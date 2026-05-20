import { FormEvent, useCallback, useEffect, useState } from "react";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";
const WS = (import.meta.env.VITE_WS_URL || "ws://localhost:8000").replace(/\/$/, "");

function getToken() {
  return localStorage.getItem("rider_token");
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

interface Order {
  id: string;
  order_number: string;
  status: string;
  total_amount: number;
  vendor_name: string;
}

export default function App() {
  const [phone, setPhone] = useState("08000000003");
  const [password, setPassword] = useState("rider12345");
  const [tab, setTab] = useState<"orders" | "earnings" | "profile">("orders");
  const [orders, setOrders] = useState<Order[]>([]);
  const [online, setOnline] = useState(false);
  const [earnings, setEarnings] = useState({ total_earnings: 0, total_deliveries: 0 });
  const [error, setError] = useState("");

  const load = useCallback(() => {
    if (!getToken()) return;
    api("/rider/orders/")
      .then((d: Order[] | { results: Order[] }) => setOrders(Array.isArray(d) ? d : d.results || []))
      .catch((e) => setError(e.message));
    api("/rider/profile/")
      .then((p: { is_online: boolean; total_earnings: number; total_deliveries: number }) => {
        setOnline(p.is_online);
        setEarnings({ total_earnings: p.total_earnings, total_deliveries: p.total_deliveries });
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(load, 20000);
    return () => clearInterval(id);
  }, [load]);

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    const ws = new WebSocket(`${WS}/ws/orders/?token=${token}`);
    ws.onmessage = () => load();
    return () => ws.close();
  }, [load]);

  async function login(e: FormEvent) {
    e.preventDefault();
    const res = await fetch(`${API}/auth/login/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ phone, password }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail);
    localStorage.setItem("rider_token", data.access);
    load();
  }

  async function toggleOnline() {
    await api("/rider/status/", {
      method: "PATCH",
      body: JSON.stringify({ is_online: !online }),
    });
    setOnline(!online);
    if (!online && navigator.geolocation) {
      navigator.geolocation.watchPosition((pos) => {
        api("/rider/location/", {
          method: "POST",
          body: JSON.stringify({
            latitude: pos.coords.latitude,
            longitude: pos.coords.longitude,
          }),
        }).catch(() => {});
      });
    }
  }

  async function acceptOrder(id: string) {
    await api(`/rider/orders/${id}/accept/`, { method: "POST" });
    load();
  }

  async function updateStatus(id: string, status: string) {
    await api(`/rider/orders/${id}/status/`, {
      method: "PATCH",
      body: JSON.stringify({ status }),
    });
    load();
  }

  if (!getToken()) {
    return (
      <form onSubmit={login} className="min-h-screen flex flex-col justify-center p-8 max-w-sm mx-auto">
        <h1 className="text-3xl font-extrabold text-[#f5b800] mb-2">DexiRush Rider</h1>
        <p className="text-sm text-cocoa/60 mb-6">Warri delivery partners</p>
        <input className="w-full border rounded-xl p-3 mb-3" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <input type="password" className="w-full border rounded-xl p-3 mb-4" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button type="submit" className="w-full bg-[#f5b800] font-bold py-3 rounded-xl">
          Go online
        </button>
      </form>
    );
  }

  return (
    <div className="min-h-screen pb-24">
      <header className="bg-[#f5b800] px-4 py-4 flex justify-between items-center">
        <div>
          <p className="text-xs font-bold uppercase opacity-70">Rider</p>
          <p className="font-extrabold text-lg">DexiRush</p>
        </div>
        <button
          type="button"
          onClick={toggleOnline}
          className={`px-4 py-2 rounded-full text-sm font-bold ${online ? "bg-green-700 text-white" : "bg-white text-cocoa"}`}
        >
          {online ? "● Online" : "○ Offline"}
        </button>
      </header>

      {error && <p className="p-4 text-rust text-sm">{error}</p>}

      {tab === "orders" && (
        <div className="p-4 space-y-4">
          <h2 className="font-bold">Your deliveries</h2>
          {orders.map((o) => (
            <article key={o.id} className="bg-white rounded-2xl p-4 shadow border border-[#f5b800]/20">
              <p className="font-bold">#{o.order_number}</p>
              <p className="text-sm text-cocoa/60">{o.vendor_name}</p>
              <p className="font-semibold mt-1">₦{o.total_amount.toLocaleString()}</p>
              <p className="text-xs uppercase mt-2 text-[#e85d04]">{o.status}</p>
              <div className="flex gap-2 mt-3 flex-wrap">
                {o.status === "ready_for_pickup" && (
                  <button type="button" className="bg-green-600 text-white text-sm px-3 py-1 rounded-lg" onClick={() => acceptOrder(o.id)}>
                    Accept pickup
                  </button>
                )}
                {o.status === "picked_up" && (
                  <button type="button" className="bg-[#f5b800] text-sm px-3 py-1 rounded-lg" onClick={() => updateStatus(o.id, "on_the_way")}>
                    Start delivery
                  </button>
                )}
                {o.status === "on_the_way" && (
                  <button type="button" className="bg-cocoa text-white text-sm px-3 py-1 rounded-lg" onClick={() => updateStatus(o.id, "delivered")}>
                    Mark delivered
                  </button>
                )}
              </div>
            </article>
          ))}
          {!orders.length && <p className="text-center text-cocoa/50 py-8">No assigned orders. Stay online!</p>}
        </div>
      )}

      {tab === "earnings" && (
        <div className="p-6">
          <div className="bg-white rounded-2xl p-6 shadow text-center">
            <p className="text-sm text-cocoa/60">Total earnings</p>
            <p className="text-4xl font-extrabold text-[#f5b800] mt-2">
              ₦{earnings.total_earnings.toLocaleString()}
            </p>
            <p className="text-sm mt-4">{earnings.total_deliveries} deliveries</p>
          </div>
        </div>
      )}

      {tab === "profile" && (
        <div className="p-6 text-center">
          <p className="text-cocoa/60">Document upload & payouts — Phase 2</p>
          <button
            type="button"
            className="mt-6 text-rust font-semibold"
            onClick={() => {
              localStorage.removeItem("rider_token");
              window.location.reload();
            }}
          >
            Sign out
          </button>
        </div>
      )}

      <nav className="fixed bottom-0 inset-x-0 bg-white border-t flex justify-around py-3">
        {(["orders", "earnings", "profile"] as const).map((t) => (
          <button
            key={t}
            type="button"
            onClick={() => setTab(t)}
            className={`text-sm font-semibold capitalize ${tab === t ? "text-[#d9a300]" : "text-cocoa/50"}`}
          >
            {t}
          </button>
        ))}
      </nav>
    </div>
  );
}
