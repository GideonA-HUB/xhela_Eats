import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import { fetchMenu, fetchVendor, type MenuCategory, type Vendor } from "@/lib/api";
import { useCart } from "@/store/cart";

export default function RestaurantDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [vendor, setVendor] = useState<Vendor | null>(null);
  const [menu, setMenu] = useState<MenuCategory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const addItem = useCart((s) => s.addItem);

  useEffect(() => {
    if (!slug) return;
    setLoading(true);
    setError("");
    Promise.all([fetchVendor(slug), fetchMenu(slug)])
      .then(([v, m]) => {
        setVendor(v);
        setMenu(Array.isArray(m) ? m : []);
      })
      .catch((e) => setError(e instanceof Error ? e.message : "Failed to load menu"))
      .finally(() => setLoading(false));
  }, [slug]);

  if (loading) return <p className="p-8 text-center">Loading menu…</p>;
  if (error) {
    return (
      <div className="max-w-lg mx-auto p-8 text-center">
        <p className="text-rust mb-4">{error}</p>
        <p className="text-sm text-cocoa/70 mb-4">
          Make sure the API is running: <code>http://localhost:8000</code>
        </p>
        <Link to="/restaurants" className="btn-primary inline-block">
          Back to restaurants
        </Link>
      </div>
    );
  }
  if (!vendor) return null;

  const itemCount = menu.reduce((n, c) => n + (c.items?.length ?? 0), 0);

  return (
    <div className="max-w-3xl mx-auto px-4 py-8">
      <Link to="/restaurants" className="text-sm text-orange mb-4 inline-block">
        ← Back
      </Link>
      <h1 className="text-2xl font-bold">{vendor.name}</h1>
      <p className="text-cocoa/70 mb-6">{vendor.description || vendor.area}</p>

      {itemCount === 0 ? (
        <p className="text-cocoa/60">No menu items available yet.</p>
      ) : (
        menu.map((cat) => (
          <section key={cat.id} className="mb-8">
            <h2 className="font-semibold text-lg mb-3 border-b border-primary/30 pb-1">
              {cat.name}
            </h2>
            <ul className="space-y-3">
              {(cat.items ?? [])
                .filter((i) => i.is_available)
                .map((item) => (
                  <li key={item.id} className="card p-4 flex justify-between items-center gap-4">
                    <div>
                      <p className="font-medium">{item.name}</p>
                      <p className="text-sm text-cocoa/60">{item.description}</p>
                      <p className="text-primary-dark font-bold mt-1">
                        ₦{item.price.toLocaleString()}
                      </p>
                    </div>
                    <button
                      type="button"
                      className="btn-primary shrink-0 py-2 px-4"
                      onClick={() =>
                        addItem(item, { id: vendor.id, name: vendor.name, slug: vendor.slug })
                      }
                    >
                      Add
                    </button>
                  </li>
                ))}
            </ul>
          </section>
        ))
      )}
    </div>
  );
}
