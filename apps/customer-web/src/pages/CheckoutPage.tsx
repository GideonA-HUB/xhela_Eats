import { FormEvent, useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { createAddress, createOrder, fetchAddresses, initializePayment, isLoggedIn } from "@/lib/api";
import { useSiteSettings } from "@/context/SiteSettingsContext";
import { useCart } from "@/store/cart";

type PaymentMethod = "cod" | "paystack" | "flutterwave";

export default function CheckoutPage() {
  const navigate = useNavigate();
  const { settings } = useSiteSettings();
  const { items, subtotal, vendorId, clear } = useCart();
  const [addresses, setAddresses] = useState<{ id: string; label: string; street: string; area: string }[]>([]);
  const [addressId, setAddressId] = useState("");
  const [notes, setNotes] = useState("");
  const [paymentMethod, setPaymentMethod] = useState<PaymentMethod>("cod");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [newAddr, setNewAddr] = useState({ street: "", area: "Effurun", label: "Home" });

  const onlinePayments = settings.enable_online_payments;

  useEffect(() => {
    if (!isLoggedIn()) {
      navigate("/login?next=/checkout");
      return;
    }
    fetchAddresses()
      .then((data) => {
        const list = Array.isArray(data) ? data : (data as { results?: typeof addresses }).results || [];
        setAddresses(list);
        const def = list.find((a: { is_default?: boolean }) => a.is_default) || list[0];
        if (def) setAddressId(def.id);
      })
      .catch(() => {});
  }, [navigate]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    if (!vendorId || !items.length) return;
    setLoading(true);
    setError("");
    try {
      let aid = addressId;
      if (!aid && newAddr.street) {
        const created = await createAddress({ ...newAddr, is_default: true });
        aid = created.id;
      }
      if (!aid) throw new Error("Please add a delivery address.");

      const method = onlinePayments && paymentMethod !== "cod" ? paymentMethod : "cod";
      const order = await createOrder({
        vendor_id: vendorId,
        address_id: aid,
        items: items.map((i) => ({ menu_item_id: i.menuItem.id, quantity: i.quantity })),
        payment_method: method,
        customer_notes: notes,
      });

      if (method === "paystack" || method === "flutterwave") {
        const pay = await initializePayment(order.id, method);
        clear();
        window.location.href = pay.authorization_url;
        return;
      }

      clear();
      navigate(`/orders/${order.id}/track`, { state: { placed: order.order_number } });
    } catch (err) {
      setError(err instanceof Error ? err.message : "Checkout failed");
    } finally {
      setLoading(false);
    }
  }

  if (!items.length) {
    return <p className="p-8 text-center">Cart is empty.</p>;
  }

  return (
    <form onSubmit={onSubmit} className="max-w-lg mx-auto px-4 py-8 space-y-6">
      <h1 className="text-2xl font-bold">Checkout</h1>
      <p className="text-lg">Subtotal: ₦{subtotal().toLocaleString()} + delivery</p>

      <fieldset className="space-y-2">
        <legend className="font-medium mb-2">Payment</legend>
        <label className="flex gap-2 items-center">
          <input
            type="radio"
            name="pay"
            checked={paymentMethod === "cod"}
            onChange={() => setPaymentMethod("cod")}
          />
          Cash on delivery
        </label>
        {onlinePayments && (
          <>
            <label className="flex gap-2 items-center">
              <input
                type="radio"
                name="pay"
                checked={paymentMethod === "paystack"}
                onChange={() => setPaymentMethod("paystack")}
              />
              Paystack (card / bank)
            </label>
            <label className="flex gap-2 items-center">
              <input
                type="radio"
                name="pay"
                checked={paymentMethod === "flutterwave"}
                onChange={() => setPaymentMethod("flutterwave")}
              />
              Flutterwave
            </label>
          </>
        )}
        {!onlinePayments && (
          <p className="text-xs text-cocoa/60">Online payments can be enabled in Django Admin → Site settings.</p>
        )}
      </fieldset>

      {addresses.length > 0 ? (
        <fieldset>
          <legend className="font-medium mb-2">Delivery address</legend>
          {addresses.map((a) => (
            <label key={a.id} className="flex gap-2 mb-2">
              <input type="radio" name="addr" value={a.id} checked={addressId === a.id} onChange={() => setAddressId(a.id)} />
              {a.label}: {a.street}, {a.area}
            </label>
          ))}
        </fieldset>
      ) : (
        <div className="space-y-2">
          <p className="font-medium">New address</p>
          <input
            className="w-full border rounded-lg px-3 py-2"
            placeholder="Street"
            value={newAddr.street}
            onChange={(e) => setNewAddr({ ...newAddr, street: e.target.value })}
            required
          />
          <input
            className="w-full border rounded-lg px-3 py-2"
            placeholder="Area"
            value={newAddr.area}
            onChange={(e) => setNewAddr({ ...newAddr, area: e.target.value })}
          />
        </div>
      )}

      <textarea
        className="w-full border rounded-lg px-3 py-2"
        placeholder="Notes for vendor"
        value={notes}
        onChange={(e) => setNotes(e.target.value)}
      />

      {error && <p className="text-rust">{error}</p>}
      <button type="submit" className="btn-primary w-full" disabled={loading}>
        {loading ? "Placing order…" : paymentMethod === "cod" ? "Place order" : "Pay & place order"}
      </button>
    </form>
  );
}
