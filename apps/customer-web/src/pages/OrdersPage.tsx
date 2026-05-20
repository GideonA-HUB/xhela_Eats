import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { fetchOrderHistory, isLoggedIn, type Order } from "@/lib/api";
import SnakeLoader from "@/components/SnakeLoader";

const STATUS_LABEL: Record<string, string> = {
  pending: "Pending",
  accepted: "Accepted",
  preparing: "Preparing",
  ready_for_pickup: "Ready",
  picked_up: "Picked up",
  on_the_way: "On the way",
  delivered: "Delivered",
  cancelled: "Cancelled",
};

export default function OrdersPage() {
  const location = useLocation();
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const placed = (location.state as { placed?: string })?.placed;

  useEffect(() => {
    if (!isLoggedIn()) {
      setLoading(false);
      return;
    }
    fetchOrderHistory()
      .then(setOrders)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="min-h-[40vh] flex items-center justify-center">
        <SnakeLoader label="Loading orders…" />
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto px-4 py-8">
      <h1 className="section-title mb-4">Your orders</h1>
      {placed && (
        <p className="card p-4 mb-4 border-primary/40 text-sm">
          Order <strong>#{placed}</strong> placed! Vendor has been notified.
        </p>
      )}
      {!isLoggedIn() ? (
        <p>
          <Link to="/login" className="text-orange font-semibold">
            Sign in
          </Link>{" "}
          to view orders.
        </p>
      ) : (
        <ul className="space-y-4">
          {orders.map((o) => (
            <li key={o.id} className="card p-5">
              <div className="flex justify-between items-start">
                <span className="font-bold">#{o.order_number}</span>
                <span className="text-xs font-bold bg-primary/25 text-cocoa px-3 py-1 rounded-full">
                  {STATUS_LABEL[o.status] || o.status}
                </span>
              </div>
              <p className="text-sm text-cocoa/70 mt-2">{o.vendor_name}</p>
              <p className="font-bold text-lg mt-1">₦{o.total_amount.toLocaleString()}</p>
              {o.status !== "delivered" && o.status !== "cancelled" && (
                <Link
                  to={`/orders/${o.id}/track`}
                  className="inline-block mt-3 text-sm font-semibold text-orange hover:underline"
                >
                  Live track →
                </Link>
              )}
            </li>
          ))}
          {!orders.length && <p className="text-cocoa/60 text-center py-8">No orders yet.</p>}
        </ul>
      )}
    </div>
  );
}
