import { FormEvent, useCallback, useEffect, useState } from "react";
import { Bar, BarChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000/api/v1";

function token() {
  return localStorage.getItem("owner_token");
}

async function api(path: string, options: RequestInit = {}) {
  const res = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      Authorization: `Bearer ${token()}`,
      ...(options.headers as object),
    },
  });
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail || res.statusText);
  return res.json();
}

type Period = "daily" | "weekly" | "monthly" | "annual";

interface LiveMap {
  riders: { user_id: string; phone: string; latitude: number; longitude: number }[];
  active_deliveries: {
    order_id: string;
    order_number: string;
    status: string;
    vendor_name: string;
    rider_id: string | null;
  }[];
}

export default function App() {
  const [dark, setDark] = useState(false);
  const [phone, setPhone] = useState("08000000001");
  const [password, setPassword] = useState("admin12345");
  const [metrics, setMetrics] = useState<Record<string, number>>({});
  const [chart, setChart] = useState<{ date: string; revenue: number }[]>([]);
  const [vendors, setVendors] = useState<{ id: string; name: string; status: string }[]>([]);
  const [orders, setOrders] = useState<{ id: string; order_number: string; status: string }[]>([]);
  const [riders, setRiders] = useState<{ id: string; user_id: string; phone: string; is_online: boolean }[]>([]);
  const [liveMap, setLiveMap] = useState<LiveMap | null>(null);
  const [period, setPeriod] = useState<Period>("weekly");
  const [report, setReport] = useState<Record<string, unknown> | null>(null);

  const load = useCallback(() => {
    if (!token()) return;
    Promise.all([
      api("/admin/metrics/live/"),
      api("/admin/analytics/revenue/?days=7"),
      api("/admin/vendors/?status=pending"),
      api("/admin/orders/?status=ready_for_pickup"),
      api("/admin/riders/"),
      api("/admin/tracking/live/"),
      api(`/admin/analytics/report/?period=${period}`),
    ]).then(([m, c, v, o, r, map, rep]) => {
      setMetrics(m);
      setChart(c);
      setVendors(Array.isArray(v) ? v : v.results || []);
      setOrders(Array.isArray(o) ? o : o.results || []);
      setRiders(Array.isArray(r) ? r : r.results || []);
      setLiveMap(map);
      setReport(rep);
    });
  }, [period]);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", dark);
  }, [dark]);

  useEffect(() => {
    load();
    const t = setInterval(load, 30000);
    return () => clearInterval(t);
  }, [load]);

  async function login(e: FormEvent) {
    e.preventDefault();
    const t = await fetch(`${API}/auth/login/`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ phone, password }),
    }).then((r) => r.json());
    localStorage.setItem("owner_token", t.access);
    load();
  }

  async function approveVendor(id: string) {
    await api(`/admin/vendors/${id}/approve/`, { method: "POST" });
    load();
  }

  async function assignRider(orderId: string, riderId: string) {
    await api(`/admin/orders/${orderId}/assign_rider/`, {
      method: "POST",
      body: JSON.stringify({ rider_id: riderId }),
    });
    load();
  }

  if (!token()) {
    return (
      <form onSubmit={login} className="max-w-sm mx-auto p-8 space-y-4">
        <h1 className="text-2xl font-bold text-primary">DexiRush Owner</h1>
        <input className="w-full border p-2 rounded dark:bg-gray-800" value={phone} onChange={(e) => setPhone(e.target.value)} />
        <input type="password" className="w-full border p-2 rounded dark:bg-gray-800" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button type="submit" className="w-full bg-primary font-bold py-2 rounded">Sign in</button>
      </form>
    );
  }

  const cards = [
    { label: "Orders today", value: metrics.orders_today },
    { label: "Revenue today", value: `₦${(metrics.gross_revenue_today || 0).toLocaleString()}` },
    { label: "Active riders", value: metrics.active_riders },
    { label: "Active vendors", value: metrics.active_vendors },
  ];

  const reportRows = report
    ? [
        { k: "Orders", v: report.total_orders },
        { k: "Delivered", v: report.delivered_orders },
        { k: "Gross revenue", v: `₦${Number(report.gross_revenue || 0).toLocaleString()}` },
        { k: "Platform fees", v: `₦${Number(report.platform_revenue || 0).toLocaleString()}` },
        { k: "Cancelled", v: report.cancelled_orders },
      ]
    : [];

  return (
    <div className={dark ? "dark min-h-screen bg-[#1a1208] text-white" : "min-h-screen bg-[#fffdf5] text-[#3d2314]"}>
      <header className="p-4 flex justify-between border-b border-primary/30">
        <h1 className="font-bold text-primary text-xl">DexiRush Ops</h1>
        <button type="button" onClick={() => setDark(!dark)} className="text-sm underline">
          {dark ? "Light" : "Dark"}
        </button>
      </header>
      <main className="max-w-6xl mx-auto p-4 grid gap-6">
        <section className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {cards.map((c) => (
            <div key={c.label} className="rounded-xl p-4 bg-white dark:bg-[#2a1f12] shadow border border-primary/20">
              <p className="text-xs opacity-70">{c.label}</p>
              <p className="text-2xl font-bold">{c.value ?? "—"}</p>
            </div>
          ))}
        </section>

        <section className="rounded-xl p-4 bg-white dark:bg-[#2a1f12]">
          <div className="flex flex-wrap gap-2 mb-4">
            {(["daily", "weekly", "monthly", "annual"] as Period[]).map((p) => (
              <button
                key={p}
                type="button"
                onClick={() => setPeriod(p)}
                className={`px-3 py-1 rounded-full text-sm font-semibold capitalize ${
                  period === p ? "bg-primary text-cocoa" : "bg-primary/10"
                }`}
              >
                {p}
              </button>
            ))}
          </div>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
            {reportRows.map((row) => (
              <div key={row.k} className="text-center p-3 rounded-lg bg-primary/5">
                <p className="text-xs opacity-70">{row.k}</p>
                <p className="font-bold">{String(row.v ?? "—")}</p>
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-xl p-4 bg-white dark:bg-[#2a1f12] h-64">
          <h2 className="font-semibold mb-2">7-day revenue</h2>
          <ResponsiveContainer width="100%" height="90%">
            <BarChart data={chart}>
              <XAxis dataKey="date" tick={{ fontSize: 10 }} />
              <YAxis tick={{ fontSize: 10 }} />
              <Tooltip />
              <Bar dataKey="revenue" fill="#f5b800" radius={4} />
            </BarChart>
          </ResponsiveContainer>
        </section>

        <section className="rounded-xl p-4 bg-white dark:bg-[#2a1f12]">
          <h2 className="font-semibold mb-3">Live map (riders & deliveries)</h2>
          <div className="grid md:grid-cols-2 gap-4 text-sm">
            <div>
              <p className="font-medium mb-2 text-primary">Online riders ({liveMap?.riders.length ?? 0})</p>
              <ul className="space-y-1 max-h-40 overflow-auto">
                {liveMap?.riders.map((r) => (
                  <li key={r.user_id}>
                    {r.phone} — {r.latitude.toFixed(4)}, {r.longitude.toFixed(4)}
                  </li>
                ))}
                {!liveMap?.riders.length && <li className="opacity-60">No GPS pings yet</li>}
              </ul>
            </div>
            <div>
              <p className="font-medium mb-2 text-primary">Active deliveries</p>
              <ul className="space-y-1 max-h-40 overflow-auto">
                {liveMap?.active_deliveries.map((d) => (
                  <li key={d.order_id}>
                    #{d.order_number} · {d.vendor_name} · {d.status}
                  </li>
                ))}
                {!liveMap?.active_deliveries.length && <li className="opacity-60">None in transit</li>}
              </ul>
            </div>
          </div>
        </section>

        <section className="grid md:grid-cols-2 gap-4">
          <div className="rounded-xl p-4 bg-white dark:bg-[#2a1f12]">
            <h2 className="font-semibold mb-2">Pending vendors</h2>
            {vendors.map((v) => (
              <p key={v.id} className="flex justify-between py-2 border-b border-primary/10">
                {v.name}
                <button type="button" className="text-primary text-sm font-bold" onClick={() => approveVendor(v.id)}>
                  Approve
                </button>
              </p>
            ))}
            {!vendors.length && <p className="text-sm opacity-60">None pending</p>}
          </div>
          <div className="rounded-xl p-4 bg-white dark:bg-[#2a1f12]">
            <h2 className="font-semibold mb-2">Assign rider (manual)</h2>
            {orders.slice(0, 5).map((o) => (
              <p key={o.id} className="text-sm py-2 border-b border-primary/10">
                #{o.order_number}
                <select
                  className="ml-2 text-xs border rounded"
                  onChange={(e) => e.target.value && assignRider(o.id, e.target.value)}
                  defaultValue=""
                >
                  <option value="">Rider…</option>
                  {riders.map((r) => (
                    <option key={r.id} value={r.user_id}>
                      {r.phone} {r.is_online ? "🟢" : ""}
                    </option>
                  ))}
                </select>
              </p>
            ))}
          </div>
        </section>
      </main>
    </div>
  );
}
