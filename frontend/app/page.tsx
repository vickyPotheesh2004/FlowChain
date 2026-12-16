"use client";

import { useEffect, useState } from "react";
import { apiBase, websocketBase } from "../lib/runtime";

type Exception = { id: string; ref: string; title: string; description?: string; severity: string; status: string; data_classification?: string };

export default function Home() {
  const [exceptions, setExceptions] = useState<Exception[]>([]);
  const [error, setError] = useState("");
  const [token, setToken] = useState<string | null>(null);
  const [email, setEmail] = useState("admin@example.test");
  const [password, setPassword] = useState("DemoPassword!123");
  const [showPassword, setShowPassword] = useState(false);
  const [signedIn, setSignedIn] = useState(false);
  const [lastUpdated, setLastUpdated] = useState<string>("");
  const [search, setSearch] = useState("");
  const [manualName, setManualName] = useState("");
  const [manualDescription, setManualDescription] = useState("");
  const [manualSeverity, setManualSeverity] = useState("medium");
  const [manualMessage, setManualMessage] = useState("");
  useEffect(() => {
    setToken(window.localStorage.getItem("flowchain_access_token"));
  }, []);
  useEffect(() => {
    if (!token) return;
    fetch(`${apiBase()}/api/v1/dashboard`, { headers: { Authorization: `Bearer ${token}` } }).then((response) => response.json()).then((data) => { setExceptions(data.exceptions ?? []); setLastUpdated(new Date().toISOString()); setSignedIn(true); }).catch(() => setError("Dashboard data is unavailable."));
    const ws = new WebSocket(`${websocketBase()}/api/v1/dashboard/stream?token=${encodeURIComponent(token)}`);
    ws.onmessage = (event) => { const data = JSON.parse(event.data); setExceptions(data.exceptions ?? []); setLastUpdated(data.updated_at ?? ""); setError(""); setSignedIn(true); };
    ws.onerror = () => setError("Live stream unavailable; retrying connection…");
    ws.onclose = () => setSignedIn(false);
    return () => ws.close();
  }, [token]);
  const visibleExceptions = exceptions.filter((item) => `${item.ref} ${item.title} ${item.severity} ${item.status}`.toLowerCase().includes(search.toLowerCase()));
  const submitManualData = async (event: React.FormEvent) => { event.preventDefault(); setManualMessage(""); try { const response = await fetch(`${apiBase()}/api/v1/manual-data`, { method: "POST", headers: { "Content-Type": "application/json", Authorization: `Bearer ${token}` }, body: JSON.stringify({ name: manualName, description: manualDescription, severity: manualSeverity }) }); if (!response.ok) throw new Error("Manual record could not be saved"); const result = await response.json(); setManualName(""); setManualDescription(""); setManualMessage(`Saved ${result.reference}. It is now registered in the database.`); } catch (error) { setManualMessage(error instanceof Error ? error.message : "Manual record could not be saved"); } };
  const signIn = async (event: React.FormEvent) => { event.preventDefault(); setError(""); try { const response = await fetch(`${apiBase()}/api/v1/auth/login`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ email, password }) }); if (!response.ok) { const detail = await response.json().catch(() => null); setError(detail?.detail?.message ?? detail?.detail ?? "Sign-in failed. Check credentials."); return; } const data = await response.json(); if (!data.access_token) { setError("Sign-in failed: the API returned no access token."); return; } window.localStorage.setItem("flowchain_access_token", data.access_token); setToken(data.access_token); } catch { setError("Cannot reach the Flowchain API. Check the API deployment or NEXT_PUBLIC_API_URL."); } };
  if (!signedIn && !token) return <main className="login"><form onSubmit={signIn}><div className="brand dark">Flowchain AI <span>SIMULATED OPERATIONS</span></div><p className="eyebrow">Predict. Investigate. Orchestrate.</p><h1>Sign in to operations</h1><label>Email<input value={email} onChange={(e) => setEmail(e.target.value)} type="email" autoComplete="username" /></label><label>Password<div className="password-row"><input value={password} onChange={(e) => setPassword(e.target.value)} type={showPassword ? "text" : "password"} autoComplete="current-password" /><button className="password-toggle" type="button" onClick={() => setShowPassword((value) => !value)} aria-pressed={showPassword}>{showPassword ? "Hide" : "Show"}</button></div></label>{error && <div className="notice">{error}</div>}<button type="submit">Sign in</button><small>Demo: admin@example.test / DemoPassword!123</small></form></main>;
  return <main className="shell">
    <aside><div className="brand">Flowchain AI <span>SIMULATED</span></div><nav><a href="/">Overview</a><a href="/exceptions">Exceptions</a><a href="/suppliers">Suppliers</a><a href="/shipments">Shipments</a><a href="/inventory">Inventory</a><a href="/approvals">Approvals</a><a href="/audit">Audit &amp; Governance</a></nav></aside>
    <section className="content"><header><div><p className="eyebrow">Manufacturing operations</p><h1>Operational overview</h1><p className="subtle">Live operational stream with searchable, database-backed exceptions.</p></div><div className="environment">Synthetic feed · live refresh</div></header>
      {error && <div className="notice">{error}</div>}
      <div className="cards"><article><small>Open exceptions</small><strong>{exceptions.length}</strong><small>Database-backed records</small></article><article><small>Critical exposure</small><strong>{exceptions.filter((e) => e.severity === "critical").length}</strong><small>Requires verified impact evidence</small></article><article><small>High priority</small><strong>{exceptions.filter((e) => ["high", "critical"].includes(e.severity)).length}</strong><small>Operational attention queue</small></article><article><small>Stream status</small><strong>{lastUpdated ? "Live" : "—"}</strong><small>{lastUpdated ? `Updated ${new Date(lastUpdated).toLocaleTimeString()}` : "Connecting"}</small></article></div>
      <section className="panel manual-panel"><div className="panel-header"><div><h2>Register operational data</h2><p>Add a manually observed disruption directly to the tenant database.</p></div><span className="badge">MANUAL ENTRY</span></div><form className="manual-form" onSubmit={submitManualData}><input aria-label="Record name" required placeholder="Record name, e.g. Port delay at Chennai" value={manualName} onChange={(event) => setManualName(event.target.value)} /><select aria-label="Severity" value={manualSeverity} onChange={(event) => setManualSeverity(event.target.value)}><option value="low">Low</option><option value="medium">Medium</option><option value="high">High</option><option value="critical">Critical</option></select><input aria-label="Description" required placeholder="What happened?" value={manualDescription} onChange={(event) => setManualDescription(event.target.value)} /><button type="submit">Save record</button></form>{manualMessage && <p className="form-message" role="status">{manualMessage}</p>}</section>
      {error && <div className="notice" role="status">{error}</div>}
      <section className="panel"><div className="panel-header"><div><h2>Priority queue</h2><p>Search by ID, name, severity, or status.</p></div><input className="search" aria-label="Search exceptions" placeholder="Search records…" value={search} onChange={(event) => setSearch(event.target.value)} /></div>{visibleExceptions.length === 0 ? <div className="empty">No matching operational records.</div> : <table><caption>Priority exceptions</caption><thead><tr><th scope="col">ID</th><th scope="col">Name</th><th scope="col">Severity</th><th scope="col">Status</th><th scope="col">Source</th></tr></thead><tbody>{visibleExceptions.map((e) => <tr key={e.id}><td><code>{e.ref}</code></td><td><strong>{e.title}</strong><small className="table-detail">{e.description}</small></td><td><span className={`badge ${e.severity}`}>{e.severity}</span></td><td>{e.status}</td><td>{e.data_classification ?? "synthetic"}</td></tr>)}</tbody></table>}</section>
    </section>
  </main>;
}
