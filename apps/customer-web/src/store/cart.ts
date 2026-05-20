import { create } from "zustand";
import { persist } from "zustand/middleware";
import type { MenuItem } from "@/lib/api";

export interface CartItem {
  menuItem: MenuItem;
  quantity: number;
  vendorId: string;
  vendorName: string;
  vendorSlug: string;
}

interface CartState {
  items: CartItem[];
  addItem: (item: MenuItem, vendor: { id: string; name: string; slug: string }) => void;
  removeItem: (menuItemId: string) => void;
  updateQty: (menuItemId: string, qty: number) => void;
  clear: () => void;
  subtotal: () => number;
  vendorId: () => string | null;
}

export const useCart = create<CartState>()(
  persist(
    (set, get) => ({
      items: [],
      addItem: (menuItem, vendor) => {
        const existing = get().items.find((i) => i.menuItem.id === menuItem.id);
        if (existing) {
          set({
            items: get().items.map((i) =>
              i.menuItem.id === menuItem.id ? { ...i, quantity: i.quantity + 1 } : i
            ),
          });
          return;
        }
        const currentVendor = get().vendorId();
        if (currentVendor && currentVendor !== vendor.id) {
          if (!confirm("Your cart has items from another restaurant. Clear and add?")) return;
          set({ items: [] });
        }
        set({
          items: [
            ...get().items,
            { menuItem, quantity: 1, vendorId: vendor.id, vendorName: vendor.name, vendorSlug: vendor.slug },
          ],
        });
      },
      removeItem: (id) => set({ items: get().items.filter((i) => i.menuItem.id !== id) }),
      updateQty: (id, qty) => {
        if (qty < 1) {
          get().removeItem(id);
          return;
        }
        set({
          items: get().items.map((i) => (i.menuItem.id === id ? { ...i, quantity: qty } : i)),
        });
      },
      clear: () => set({ items: [] }),
      subtotal: () => get().items.reduce((s, i) => s + i.menuItem.price * i.quantity, 0),
      vendorId: () => get().items[0]?.vendorId ?? null,
    }),
    { name: "dexirush-cart" }
  )
);
