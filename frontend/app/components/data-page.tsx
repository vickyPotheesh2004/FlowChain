"use client";
import { useEffect, useState } from "react";

export function DataPage({ title, endpoint }: { title: string; endpoint: string }) {
  const [rows, setRows] = useState<Record<string, unknown>[]>([]);
  const [message, setMessage] = useState("Loading verified records…");
  useEffect(() => { const token = window.localStorage.getItem("flowchain_access_token"); if (!token) { setMessage("Sign in from Overview first."); return; } fetch(`${process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}/api/v1/${endpoint}`, { headers: { Authorization: `Bearer ${token}` } }).then(async (r) => { if (!r.ok) throw new Error("Unable to load records"); return r.json(); }).then((data) => { setRows(Array.isArray(data) ? data : data.exceptions ?? []); setMessage(""); }).catch((e) => setMessage(e.message)); }, [endpoint]);
  return <main className="content"><header><div><p className="eyebrow">Flowchain AI workspace</p><h1>{title}</h1></div><div className="environment" aria-label="Data environment">Verified records · synthetic</div></header><section className="panel" aria-live="polite">{message ? <div className="empty">{message}</div> : rows.length === 0 ? <div className="empty">No records available for this organization.</div> : <table><caption>{title} records</caption><thead><tr>{Object.keys(rows[0]).map((key) => <th scope="col" key={key}>{key.replaceAll("_", " ")}</th>)}</tr></thead><tbody>{rows.map((row, i) => <tr key={String(row.id ?? i)}>{Object.values(row).map((value, j) => <td key={j}>{String(value ?? "—")}</td>)}</tr>)}</tbody></table>}</section></main>;
}
