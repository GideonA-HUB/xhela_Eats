import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import { SiteSettingsProvider } from "@/context/SiteSettingsContext";
import { isLoggedIn, registerPushToken } from "@/lib/api";
import App from "./App";
import "./index.css";

if (isLoggedIn()) {
  const token = `web-${crypto.randomUUID()}`;
  registerPushToken(token).catch(() => {});
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <BrowserRouter>
      <SiteSettingsProvider>
        <App />
      </SiteSettingsProvider>
    </BrowserRouter>
  </React.StrictMode>
);
