"use client";

import { useEffect, useState } from "react";

type Exception = { id: string; ref: string; title: string; severity: string; status: string };

export default function Home() {
  const [exceptions, setExceptions] = useState<Exception[]>([]);
  const [error, setError] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [email, setEmail] = useState("admin@example.test");
  const [password, setPassword] = useState("DemoPassword!123");
  const [signedIn, setSignedIn] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<string>("");
  useEffect(() => {
    setToken(window.localStorage.getItem("flowchain_access_token"));
  }, []);
  useEffect(() => {
    if (!token) return;
    const api = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
    const ws = new WebSocket(`${api.replace("http", "ws")}/api/v1/dashboard/stream?token=${encodeURIComponent(token)}`);
    ws.onmessage = (event) => { const data = JSON.parse(event.data); setExceptions(data.exceptions ?? []); setLastUpdated(data.updated_at ?? ""); setError(""); setSignedIn(true); };
    ws.onerror = () => setError("Live stream unavailable; retrying connection…");
    ws.onclose = () => setSignedIn(false);
    return () => ws.close();
  }, [token]);
  const signIn = async (event: React.FormEvent) => { event.preventDefault(); setError(""); const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) }); if (!response.ok) { setError("Sign-in failed. Check credentials."); return; } const data = await response.json(); window.localStorage.setItem("flowchain_access_token", data.access_token); setToken(data.access_token); };
  if (!signedIn && !token) return <main className="login"><form onSubmit={signIn}><div className="brand dark">Flowchain AI <span>SIMULATED OPERATIONS</span></div><p className="eyebrow">Predict. Investigate. Orchestrate.</p><h1>Sign in to operations</h1><label>Email<input value={email} onChange={(e) => setEmail(e.target.value)} type="email" /></label><label>Password<input value={password} onChange={(e) => setPassword(e.target.value)} type="password" /></label>{error && <div className="notice">{error}</div>}<button type="submit">Sign in</button><small>Demo: admin@example.test / DemoPassword!123</small></form></main>;
  return <main className="shell">
    <aside><div className="brand">Flowchain AI <span>SIMULATED</span></div><nav><a href="/">Overview</a><a href="/exceptions">Exceptions</a><a href="/suppliers">Suppliers</a><a href="/shipments">Shipments</a><a href="/inventory">Inventory</a><a href="/approvals">Approvals</a><a href="/audit">Audit &amp; Governance</a></nav></aside>
    <section className="content"><header><div><p className="eyebrow">Manufacturing operations</p><h1>Operational overview</h1></div><div className="environment">Demo data · synthetic</div></header>
      {error && <div className="notice">{error}</div>}
      <div className="cards"><article><small>Open exceptions</small><strong>{exceptions.length}</strong><small>Live organization stream</small></article><article><small>Critical exposure</small><strong>{exceptions.filter((e) => e.severity === "critical").length}</strong><small>Requires verified impact evidence</small></article><article><small>Stream status</small><strong>{lastUpdated ? "Live" : "—"}</strong><small>{lastUpdated ? `Updated ${new Date(lastUpdated).toLocaleTimeString()}` : "Connecting"}</small></article></div>
      {error && <div className="notice" role="status">{error}</div>}
      <section className="panel"><div className="panel-header"><div><h2>Priority queue</h2><p>Evidence-backed exceptions requiring attention</p></div></div>{exceptions.length === 0 ? <div className="empty">No authenticated exception data loaded.</div> : <table><caption>Priority exceptions</caption><thead><tr><th scope="col">Reference</th><th scope="col">Issue</th><th scope="col">Severity</th><th scope="col">Status</th></tr></thead><tbody>{exceptions.map((e) => <tr key={e.id}><td>{e.ref}</td><td>{e.title}</td><td><span className={`badge ${e.severity}`}>{e.severity}</span></td><td>{e.status}</td></tr>)}</tbody></table>}</section>
    </section>
  </main>;
}
