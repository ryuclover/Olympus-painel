import React from "react";
import ReactDOM from "react-dom/client";
import { AuthProvider } from "./contexts/AuthContext";
import { App } from "./App";
import "./index.css";

const originalFetch = window.fetch.bind(window);
const apiOrigin = import.meta.env.DEV ? "" : "http://127.0.0.1:9001";
window.fetch = (input, init) => {
  if (typeof input === "string" && input.startsWith("/api/")) {
    return originalFetch(`${apiOrigin}${input}`, init);
  }
  return originalFetch(input, init);
};

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <AuthProvider>
      <App />
    </AuthProvider>
  </React.StrictMode>
);
