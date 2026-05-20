import { useEffect, useState } from "react";
import SnakeLoader from "./SnakeLoader";

interface RefreshOverlayProps {
  refreshing: boolean;
}

/** Full-screen snake refresh while data reloads */
export default function RefreshOverlay({ refreshing }: RefreshOverlayProps) {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    if (refreshing) {
      setVisible(true);
      return;
    }
    const t = setTimeout(() => setVisible(false), 300);
    return () => clearTimeout(t);
  }, [refreshing]);

  if (!visible) return null;

  return (
    <div
      className={`fixed inset-0 z-[100] flex items-center justify-center bg-cream/90 backdrop-blur-md transition-opacity duration-300 ${
        refreshing ? "opacity-100" : "opacity-0 pointer-events-none"
      }`}
    >
      <SnakeLoader size="lg" label="Refreshing…" />
    </div>
  );
}
