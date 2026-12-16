export function apiBase(): string {
  const configured = process.env.NEXT_PUBLIC_API_URL?.trim();
  if (configured) return configured.replace(/\/$/, "");
  if (process.env.NODE_ENV !== "production") return "http://localhost:8000";
  if (typeof window !== "undefined" && window.location.hostname !== "localhost" && window.location.hostname !== "127.0.0.1") {
    return "/api/backend";
  }
  return "http://localhost:8000";
}

export function websocketBase(): string {
  const base = apiBase();
  if (base.startsWith("/")) return `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}${base}`;
  return base.replace(/^http:/, "ws:").replace(/^https:/, "wss:");
}
