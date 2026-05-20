import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { fetchVendors, type Vendor } from "@/lib/api";
import SnakeLoader from "@/components/SnakeLoader";
import RefreshOverlay from "@/components/RefreshOverlay";

export default function RestaurantsPage() {
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");

  const load = useCallback(async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    else setLoading(true);
    setError("");
    try {
      setVendors(await fetchVendors());
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return (
      <div className="min-h-[50vh] flex items-center justify-center">
        <SnakeLoader size="lg" label="Finding restaurants…" />
      </div>
    );
  }

  return (
  <>
    <RefreshOverlay refreshing={refreshing} />
    <div className="max-w-6xl mx-auto px-4 py-8">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
        <div>
          <h1 className="section-title">Restaurants in Warri</h1>
          <p className="text-cocoa/60 mt-1">Fresh meals from trusted local partners</p>
        </div>
        <button
          type="button"
          onClick={() => load(true)}
          className="btn-ghost text-sm !py-2 self-start"
          disabled={refreshing}
        >
          ↻ Refresh
        </button>
      </div>

      {error && (
        <div className="card p-4 mb-6 border-rust/30 text-rust">{error}</div>
      )}

      <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
        {vendors.map((v, i) => (
          <motion.div
            key={v.id}
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.06 }}
          >
            <Link
              to={`/restaurants/${v.slug}`}
              className="card block group hover:shadow-glow hover:-translate-y-1 transition-all duration-300"
            >
              <div className="h-40 bg-gradient-to-br from-primary/40 via-primary-light/30 to-orange/20 flex items-center justify-center relative overflow-hidden">
                {v.logo_url ? (
                  <img src={v.logo_url} alt="" className="h-20 w-20 object-contain rounded-2xl" />
                ) : (
                  <span className="text-6xl animate-float">🍽️</span>
                )}
                <span className="absolute top-3 right-3 rounded-full bg-white/90 px-2 py-0.5 text-xs font-bold text-cocoa">
                  ★ {v.average_rating}
                </span>
              </div>
              <div className="p-5">
                <h2 className="font-bold text-lg group-hover:text-orange transition">{v.name}</h2>
                <p className="text-sm text-cocoa/55 mt-1">
                  {v.area} · {v.category_name}
                </p>
                <p className="text-xs text-primary-dark font-semibold mt-3">
                  {v.estimated_prep_minutes} min prep · Order →
                </p>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>
    </div>
  </>
  );
}
