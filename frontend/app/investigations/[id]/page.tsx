"use client";
import { useEffect, useState } from "react";
import { apiBase } from "../../../lib/runtime";

export default function InvestigationPage({ params }: { params: Promise<{ id: string }> }) {
  const [data, setData] = useState<{ status?: string; trace_id?: string; error?: string }>({});
  const [options, setOptions] = useState<{ action_type: string; title: string; feasibility: string; expected_benefit: string; missing_information: string[] }[]>([]);
  useEffect(() => { params.then(({ id }) => { const token = window.localStorage.getItem("flowchain_access_token"); if (!token) { setData({ error: "Sign in required" }); return; } const headers = { Authorization: `Bearer ${token}` }; const api = apiBase(); fetch(`${api}/api/v1/exceptions/${id}/investigate`, { method: "POST", headers }).then(async (r) => { if (!r.ok) throw new Error("Investigation failed"); return r.json(); }).then(setData).catch((e) => setData({ error: e.message })); fetch(`${api}/api/v1/exceptions/${id}/recovery-options`, { headers }).then((r) => r.json()).then((r) => setOptions(r.options ?? [])); }); }, [params]);
  return <main className="content"><header><div><p className="eyebrow">Flowchain AI investigation workspace</p><h1>Investigation</h1></div><div className="environment">Evidence-first · simulated</div></header><section className="panel" aria-live="polite"><h2>Workflow status</h2><p>{data.error ?? data.status ?? "Running investigation…"}</p>{data.trace_id && <small>Trace: {data.trace_id}</small>}</section><section className="panel"><h2>Recovery options</h2>{options.length === 0 ? <div className="empty">No options available.</div> : <div className="cards">{options.map((option) => <article key={option.action_type}><small>{option.feasibility}</small><h3>{option.title}</h3><p>{option.expected_benefit}</p><small>{option.missing_information.length ? `Missing: ${option.missing_information.join(", ")}` : "Constraints supplied"}</small></article>)}</div>}</section></main>;
}
