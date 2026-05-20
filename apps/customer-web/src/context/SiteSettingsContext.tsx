import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { apiFetch } from "@/lib/api";

export interface SiteSettings {
  site_name: string;
  tagline: string;
  logo_url: string;
  logo_dark_url: string;
  favicon_url: string;
  apple_touch_icon_url: string;
  pwa_icon_192_url: string;
  pwa_icon_512_url: string;
  theme_color: string;
  chrome_theme_color: string;
  meta_description: string;
  og_image_url: string;
  hero_title: string;
  hero_subtitle: string;
  maintenance_mode: boolean;
  maintenance_message: string;
  enable_online_payments: boolean;
  paystack_public_key: string;
  default_delivery_fee: number;
}

interface SiteContextValue {
  settings: SiteSettings | null;
  loading: boolean;
  refresh: () => Promise<void>;
}

const defaults: SiteSettings = {
  site_name: "DexiRush",
  tagline: "Warri's premium food delivery",
  logo_url: "",
  logo_dark_url: "",
  favicon_url: "",
  apple_touch_icon_url: "",
  pwa_icon_192_url: "",
  pwa_icon_512_url: "",
  theme_color: "#f5b800",
  chrome_theme_color: "#f5b800",
  meta_description: "Order food in Warri with DexiRush",
  og_image_url: "",
  hero_title: "Fast food. Trusted logistics.",
  hero_subtitle: "Delivered across Warri with live tracking.",
  maintenance_mode: false,
  maintenance_message: "",
  enable_online_payments: false,
  paystack_public_key: "",
  default_delivery_fee: 800,
};

const SiteContext = createContext<SiteContextValue>({
  settings: defaults,
  loading: true,
  refresh: async () => {},
});

export function SiteSettingsProvider({ children }: { children: ReactNode }) {
  const [settings, setSettings] = useState<SiteSettings | null>(null);
  const [loading, setLoading] = useState(true);

  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const data = await apiFetch<SiteSettings>("/site-settings/");
      setSettings(data);
      applyBrandingToDocument(data);
    } catch {
      setSettings(defaults);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const value = useMemo(
    () => ({ settings: settings ?? defaults, loading, refresh }),
    [settings, loading, refresh]
  );

  return <SiteContext.Provider value={value}>{children}</SiteContext.Provider>;
}

export function useSiteSettings() {
  return useContext(SiteContext);
}

function applyBrandingToDocument(s: SiteSettings) {
  document.title = s.site_name;
  const meta = document.querySelector('meta[name="description"]');
  if (meta) meta.setAttribute("content", s.meta_description);
  let theme = document.querySelector('meta[name="theme-color"]');
  if (!theme) {
    theme = document.createElement("meta");
    theme.setAttribute("name", "theme-color");
    document.head.appendChild(theme);
  }
  theme.setAttribute("content", s.chrome_theme_color || s.theme_color);

  setLink("icon", s.favicon_url);
  setLink("apple-touch-icon", s.apple_touch_icon_url);
  if (s.pwa_icon_192_url) setLink("icon", s.pwa_icon_192_url, "192x192");
}

function setLink(rel: string, href: string, sizes?: string) {
  if (!href) return;
  let el = document.querySelector(`link[rel="${rel}"]${sizes ? `[sizes="${sizes}"]` : ""}`) as HTMLLinkElement | null;
  if (!el) {
    el = document.createElement("link");
    el.rel = rel;
    if (sizes) el.sizes = sizes;
    document.head.appendChild(el);
  }
  el.href = href;
}
