import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { apiFetch, type Order } from "@/lib/api";
import { useOrderSocket } from "@/hooks/useOrderSocket";
import SnakeLoader from "@/components/SnakeLoader";

const STEPS = [
  "pending",
  "accepted",
  "preparing",
  "ready_for_pickup",
  "picked_up",
  "on_the_way",
  "delivered",
];

const LABELS: Record<string, string> = {
  pending: "Order placed",
  accepted: "Restaurant accepted",
  preparing: "Preparing your food",
  ready_for_pickup: "Ready for pickup",
  picked_up: "Rider picked up",
  on_the_way: "On the way to you",
  delivered: "Delivered",
  cancelled: "Cancelled",
};

export default function TrackOrderPage() {
  const { orderId } = useParams<{ orderId: string }>();
  const [order, setOrder] = useState<Order | null>(null);
  const [loading, setLoading] = useState(true);
  const { lastUpdate, connected } = useOrderSocket(!!orderId);

  useEffect(() => {
    if (!orderId) return;
    apiFetch<Order>(`/orders/${orderId}/`)
      .then(setOrder)
      .finally(() => setLoading(false));
  }, [orderId]);

  useEffect(() => {
    if (lastUpdate?.order_id === orderId) {
      setOrder((o) => (o ? { ...o, status: lastUpdate.status } : o));
    }
  }, [lastUpdate, orderId]);

  if (loading) {
    return (
      <div className="min-h-[50vh] flex items-center justify-center">
        <SnakeLoader label="Loading live tracking…" />
      </div>
    );
  }

  if (!order) {
    return (
      <div className="p-8 text-center">
        <p>Order not found.</p>
        <Link to="/orders" className="text-orange font-semibold">
          Back to orders
        </Link>
      </div>
    );
  }

  const currentIdx = STEPS.indexOf(order.status);

  return (
    <div className="max-w-lg mx-auto px-4 py-8">
      <Link to="/orders" className="text-sm text-orange mb-4 inline-block">
        ← Orders
      </Link>
      <h1 className="section-title">Track order</h1>
      <p className="text-cocoa/60 mt-1">#{order.order_number}</p>
      <p className="text-xs mt-2 flex items-center gap-2">
        <span
          className={`h-2 w-2 rounded-full ${connected ? "bg-green-500 animate-pulse" : "bg-gray-400"}`}
        />
        {connected ? "Live updates on" : "Connecting…"}
      </p>

      <div className="card p-6 mt-8">
        <ul className="space-y-6">
          {STEPS.map((step, i) => {
            const done = currentIdx >= i && order.status !== "cancelled";
            const active = order.status === step;
            return (
              <li key={step} className="flex gap-4">
                <div
                  className={`flex h-10 w-10 shrink-0 items-center justify-center rounded-full text-sm font-bold ${
                    done
                      ? "bg-primary text-cocoa shadow-glow"
                      : "bg-cocoa/10 text-cocoa/40"
                  } ${active ? "ring-2 ring-orange ring-offset-2" : ""}`}
                >
                  {done ? "✓" : i + 1}
                </div>
                <div>
                  <p className={`font-semibold ${done ? "text-cocoa" : "text-cocoa/40"}`}>
                    {LABELS[step]}
                  </p>
                  {active && (
                    <p className="text-xs text-primary-dark font-medium mt-0.5">In progress</p>
                  )}
                </div>
              </li>
            );
          })}
        </ul>
      </div>

      <p className="text-center mt-6 text-lg font-bold">
        Total: ₦{order.total_amount.toLocaleString()}
      </p>
    </div>
  );
}
