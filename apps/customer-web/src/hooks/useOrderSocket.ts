import { useEffect, useRef, useState } from "react";

const WS_BASE = (import.meta.env.VITE_WS_URL || "ws://localhost:8000").replace(/\/$/, "");

export interface OrderUpdate {
  order_id: string;
  order_number: string;
  status: string;
}

export function useOrderSocket(enabled: boolean) {
  const [lastUpdate, setLastUpdate] = useState<OrderUpdate | null>(null);
  const [connected, setConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!enabled) return;

    const raw = localStorage.getItem("dexirush_tokens");
    const token = raw ? JSON.parse(raw).access : null;
    if (!token) return;

    const ws = new WebSocket(`${WS_BASE}/ws/orders/?token=${token}`);
    wsRef.current = ws;

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (ev) => {
      try {
        const data = JSON.parse(ev.data) as OrderUpdate;
        setLastUpdate(data);
      } catch {
        /* ignore */
      }
    };

    return () => {
      ws.close();
    };
  }, [enabled]);

  return { lastUpdate, connected };
}
