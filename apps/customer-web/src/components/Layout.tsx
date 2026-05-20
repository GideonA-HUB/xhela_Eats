import { Link, Outlet, useLocation } from "react-router-dom";
import { useSiteSettings } from "@/context/SiteSettingsContext";
import { useCart } from "@/store/cart";
import { isLoggedIn } from "@/lib/api";
import SnakeLoader from "./SnakeLoader";

export default function Layout() {
  const location = useLocation();
  const { settings, loading } = useSiteSettings();
  const count = useCart((s) => s.items.reduce((n, i) => n + i.quantity, 0));
  const hideNav = location.pathname === "/";

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <SnakeLoader size="lg" label="Loading DexiRush…" />
      </div>
    );
  }

  if (settings?.maintenance_mode) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center p-8 text-center">
        <SnakeLoader size="md" />
        <h1 className="text-2xl font-bold mt-8">{settings.site_name}</h1>
        <p className="text-cocoa/70 mt-2 max-w-md">{settings.maintenance_message}</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex flex-col pb-20 md:pb-0">
      <header className="sticky top-0 z-40 glass-nav">
        <div className="max-w-6xl mx-auto px-4 py-3 flex items-center justify-between">
          <Link to="/" className="flex items-center gap-3 group">
            {settings?.logo_url ? (
              <img
                src={settings.logo_url}
                alt={settings.site_name}
                className="h-10 w-auto object-contain"
              />
            ) : (
              <span className="flex h-10 w-10 items-center justify-center rounded-2xl bg-primary font-black text-cocoa shadow-glow">
                D
              </span>
            )}
            <span className="text-xl font-extrabold text-cocoa group-hover:text-primary-dark transition-colors">
              {settings?.site_name ?? "DexiRush"}
            </span>
          </Link>
          <nav className="hidden md:flex gap-8 text-sm font-semibold">
            <Link to="/restaurants" className="hover:text-orange transition-colors">
              Order food
            </Link>
            {isLoggedIn() && (
              <Link to="/orders" className="hover:text-orange transition-colors">
                My orders
              </Link>
            )}
          </nav>
          <div className="flex items-center gap-3">
            <Link
              to="/cart"
              className="relative flex h-11 w-11 items-center justify-center rounded-2xl bg-primary/25 hover:bg-primary/40 transition"
            >
              <span className="text-lg">🛒</span>
              {count > 0 && (
                <span className="absolute -top-1 -right-1 flex h-5 w-5 items-center justify-center rounded-full bg-rust text-[10px] font-bold text-white">
                  {count}
                </span>
              )}
            </Link>
            {isLoggedIn() ? (
              <Link to="/orders" className="hidden sm:block text-sm font-semibold">
                Account
              </Link>
            ) : (
              <Link to="/login" className="btn-primary text-sm !py-2.5 !px-5">
                Sign in
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1">
        <Outlet />
      </main>

      {!hideNav && (
        <nav className="md:hidden fixed bottom-0 inset-x-0 z-50 glass-nav border-t border-primary/25">
          <div className="flex justify-around py-2">
            <NavItem to="/" icon="🏠" label="Home" active={location.pathname === "/"} />
            <NavItem
              to="/restaurants"
              icon="🍽️"
              label="Eat"
              active={location.pathname.startsWith("/restaurants")}
            />
            <NavItem to="/cart" icon="🛒" label="Cart" badge={count} active={location.pathname === "/cart"} />
            <NavItem
              to={isLoggedIn() ? "/orders" : "/login"}
              icon="👤"
              label="You"
              active={location.pathname === "/orders" || location.pathname === "/login"}
            />
          </div>
        </nav>
      )}
    </div>
  );
}

function NavItem({
  to,
  icon,
  label,
  badge,
  active,
}: {
  to: string;
  icon: string;
  label: string;
  badge?: number;
  active?: boolean;
}) {
  return (
    <Link
      to={to}
      className={`flex flex-col items-center px-4 py-1 text-[10px] font-semibold relative transition ${
        active ? "text-primary-dark" : "text-cocoa/60"
      }`}
    >
      <span className={`text-xl mb-0.5 ${active ? "scale-110" : ""}`}>{icon}</span>
      {label}
      {badge ? (
        <span className="absolute top-0 right-2 flex h-4 w-4 items-center justify-center rounded-full bg-rust text-[9px] text-white font-bold">
          {badge}
        </span>
      ) : null}
    </Link>
  );
}
