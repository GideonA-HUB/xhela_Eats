import { Link } from "react-router-dom";
import { useCart } from "@/store/cart";

export default function CartPage() {
  const { items, subtotal, updateQty, removeItem } = useCart();

  if (!items.length) {
    return (
      <div className="max-w-lg mx-auto px-4 py-16 text-center">
        <p className="text-xl mb-4">Your cart is empty</p>
        <Link to="/restaurants" className="btn-primary inline-block">
          Browse restaurants
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-lg mx-auto px-4 py-8">
      <h1 className="text-2xl font-bold mb-6">Your cart</h1>
      <ul className="space-y-4 mb-6">
        {items.map((i) => (
          <li key={i.menuItem.id} className="card p-4 flex justify-between items-center">
            <div>
              <p className="font-medium">{i.menuItem.name}</p>
              <p className="text-sm text-cocoa/60">₦{i.menuItem.price.toLocaleString()} each</p>
            </div>
            <div className="flex items-center gap-2">
              <button
                type="button"
                className="w-8 h-8 rounded-full bg-primary/30"
                onClick={() => updateQty(i.menuItem.id, i.quantity - 1)}
              >
                −
              </button>
              <span>{i.quantity}</span>
              <button
                type="button"
                className="w-8 h-8 rounded-full bg-primary"
                onClick={() => updateQty(i.menuItem.id, i.quantity + 1)}
              >
                +
              </button>
              <button type="button" className="text-rust text-sm ml-2" onClick={() => removeItem(i.menuItem.id)}>
                Remove
              </button>
            </div>
          </li>
        ))}
      </ul>
      <p className="text-xl font-bold mb-4">Subtotal: ₦{subtotal().toLocaleString()}</p>
      <p className="text-sm text-cocoa/60 mb-4">Delivery fee calculated at checkout (from ₦800)</p>
      <Link to="/checkout" className="btn-primary block text-center w-full">
        Checkout
      </Link>
    </div>
  );
}
