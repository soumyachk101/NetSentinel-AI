"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { ShieldIcon } from "@/lib/icons";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { LoadingSkeleton, TableSkeleton } from "@/components/ui/LoadingSkeleton";
import { getHistory, clearHistory, getSessionDetails } from "@/services/history";
import { formatDate } from "@/lib/utils";
import type { HistoryEntry, SessionDetails } from "@/types";

const SEVERITY_MAP: Record<string, { variant: "success" | "warning" | "danger" | "default"; label: string }> = {
 benign: { variant: "success", label: "Benign" },
 DoS: { variant: "warning", label: "DoS" },
 DDoS: { variant: "danger", label: "DDoS" },
 PortScan: { variant: "warning", label: "Port Scan" },
 BruteForce: { variant: "danger", label: "Brute Force" },
 WebAttack: { variant: "danger", label: "Web Attack" },
 Infiltration: { variant: "danger", label: "Infiltration" },
 Bot: { variant: "warning", label: "Bot" },
};

export default function HistoryPage() {
 const [entries, setEntries] = useState<HistoryEntry[]>([]);
 const [loading, setLoading] = useState(true);
 const [selected, setSelected] = useState<SessionDetails | null>(null);
 const [detailLoading, setDetailLoading] = useState(false);
 const [searchQuery, setSearchQuery] = useState("");

 const load = useCallback(async () => {
 setLoading(true);
 try {
 const data = await getHistory();
 setEntries(Array.isArray(data) ? data : []);
 } catch {
 setEntries([]);
 } finally {
 setLoading(false);
 }
 }, []);

 useEffect(() => { // eslint-disable-next-line react-hooks/purity
 void load();
 }, [load]);

 async function handleClear() {
 if (!confirm("Clear all analysis history? This cannot be undone.")) return;
 setLoading(true);
 try {
 await clearHistory();
 setEntries([]);
 setSelected(null);
 } catch {
 // ignore
 } finally {
 setLoading(false);
 }
 }

 async function handleView(entry: HistoryEntry) {
 setDetailLoading(true);
 setSelected(null);
 try {
 const details = await getSessionDetails(entry.session_id);
 setSelected(details);
 } catch {
 setSelected({
 ...entry,
 feature_importance: [],
 mitigation_steps: [],
 timeline: [],
 probability_distribution: {},
 });
 } finally {
 setDetailLoading(false);
 }
 }

 async function handleDelete(sessionId: string) {
 if (!confirm("Delete this session? This cannot be undone.")) return;
 setLoading(true);
 try {
 await fetch(`/api/v1/history/${sessionId}`, { method: "DELETE" }).then((r) => {
 if (!r.ok) throw new Error("Delete failed");
 });
 setEntries((prev) => prev.filter((h) => h.session_id !== sessionId));
 if (selected?.session_id === sessionId) setSelected(null);
 } catch {
 // ignore
 } finally {
 setLoading(false);
 }
 }

 const filtered = entries.filter((entry) =>
 searchQuery.trim() === "" ||
 entry.attack_type.toLowerCase().includes(searchQuery.toLowerCase()) ||
 entry.session_id.toLowerCase().includes(searchQuery.toLowerCase())
 );

 const getSeverity = (attackType: string) => {
 return SEVERITY_MAP[attackType] ?? { variant: "default" as const, label: attackType };
 };

 return (
 <AppShell>
 <div className="max-w-6xl mx-auto space-y-6">
 {/* Header */}
 <div className="flex items-center justify-between">
 <div>
 <h1 className="text-3xl font-bold text-gradient tracking-tight">
 Analysis History
 </h1>
 <p className="text-sm text-slate-400 mt-2">
 {entries.length} session{entries.length !== 1 ? "s" : ""} recorded
 </p>
 </div>
 {entries.length > 0 && (
 <Button variant="destructive" onClick={handleClear} disabled={loading}>
 Clear All
 </Button>
 )}
 </div>

 {/* Loading state */}
 {loading && entries.length === 0 ? (
 <TableSkeleton rows={6} columns={6} />
 ) : entries.length === 0 ? (
 <Card>
 <div className="flex flex-col items-center justify-center py-16 text-center">
 <ShieldIcon className="h-16 w-16 text-slate-700 mb-4" />
 <p className="text-lg font-medium text-slate-300">No sessions yet</p>
 <p className="text-sm text-slate-500 mt-1 max-w-md">
 Run an analysis on the Analyze page to start building your session history.
 </p>
 <Link href="/analyze">
 <Button variant="cyber" className="mt-4">New Analysis</Button>
 </Link>
 </div>
 </Card>
 ) : (
 <Card padding="none" className="animate-fade-in">
 {/* Search bar */}
 <div className="px-5 py-3 border-b border-slate-700/60">
 <div className="relative max-w-sm">
 <svg className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <circle cx="11" cy="11" r="7" />
 <line x1="16" y1="16" x2="21" y2="21" />
 </svg>
 <input
 type="text"
 value={searchQuery}
 onChange={(e) => setSearchQuery(e.target.value)}
 placeholder="Search sessions..."
 className="w-full pl-9 pr-3 py-2 text-sm bg-slate-800 border border-slate-700 rounded-lg text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
 />
 </div>
 </div>

 <div className="overflow-x-auto">
 <table className="w-full text-sm">
 <thead>
 <tr className="border-b border-slate-700/60 bg-slate-800/30">
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Session
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Attack Type
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Confidence
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Status
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Date
 </th>
 <th className="text-right py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Actions
 </th>
 </tr>
 </thead>
 <tbody>
 {filtered.length === 0 && searchQuery.trim() !== "" ? (
 <tr>
 <td colSpan={6} className="text-center py-8 text-sm text-slate-500">
 No sessions match "{searchQuery}"
 </td>
 </tr>
 ) : (
 filtered.map((entry, idx) => {
 const sev = getSeverity(entry.attack_type);
 const isAlt = idx % 2 === 1;
 return (
 <tr
 key={entry.session_id}
 className={`
 border-b border-slate-800/50 hover:bg-slate-800/40 transition-colors
 ${isAlt ? "bg-slate-900/30" : ""}
 `}
 >
 <td className="py-3 px-4 font-mono text-xs text-slate-400 max-w-[160px] truncate" title={entry.session_id}>
 {entry.session_id.slice(0, 12)}...
 </td>
 <td className="py-3 px-4">
 <Badge variant={sev.variant}>{sev.label}</Badge>
 </td>
 <td className="py-3 px-4 min-w-[140px]">
 <div className="flex items-center gap-2">
 <div className="flex-1 h-1.5 bg-slate-700 rounded-full overflow-hidden">
 <div
 className="h-full bg-cyan-500 rounded-full transition-all"
 style={{ width: `${(entry.confidence * 100).toFixed(0)}%` }}
 />
 </div>
 <span className="text-xs text-slate-400 font-mono w-10 text-right">
 {(entry.confidence * 100).toFixed(0)}%
 </span>
 </div>
 </td>
 <td className="py-3 px-4 text-slate-400 text-xs truncate max-w-[140px]" title={entry.file_name || ""}>
 {entry.file_name ? (
 <span className="flex items-center gap-1">
 <span className="text-accent-cyan">&#9679;</span>
 {entry.file_name}
 </span>
 ) : (
 <span className="italic">No file</span>
 )}
 </td>
 <td className="py-3 px-4 text-slate-400 text-xs whitespace-nowrap">
 {formatDate(entry.timestamp)}
 </td>
 <td className="py-3 px-4">
 <div className="flex items-center justify-end gap-1">
 <Button
 size="sm"
 variant="ghost"
 onClick={() => handleView(entry)}
 disabled={detailLoading}
 >
 View
 </Button>
 <Button
 size="sm"
 variant="ghost"
 onClick={() => handleDelete(entry.session_id)}
 disabled={loading}
 className="text-red-400 hover:text-red-300 hover:bg-red-500/10"
 >
 <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M14.74 9l-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 01-2.244 2.077H8.084a2.25 2.25 0 01-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 00-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 013.478-.397m7.5 0v-.916c0-1.061-.94-1.75-1.816-1.618l-3.04 1.164c-.53.203-1.128.31-1.748.31H9.18c-.62 0-1.217-.107-1.748-.31l-3.04-1.164c-.876-.132-1.816.557-1.816 1.618v.916" />
 </svg>
 </Button>
 </div>
 </td>
 </tr>
 );
 })
 )}
 </tbody>
 </table>
 </div>
 </Card>
 )}

 {/* Detail Modal */}
 {(selected || detailLoading) && (
 <div className="fixed inset-0 z-50 flex items-center justify-center p-4" onClick={() => setSelected(null)}>
 <div className="absolute inset-0 bg-black/60 backdrop-blur-sm" />
 <div
 className="relative z-10 w-full max-w-lg max-h-[80vh] overflow-y-auto animate-scale-in"
 onClick={(e) => e.stopPropagation()}
 >
 <Card className="w-full">
 {detailLoading ? (
 <div className="p-6 space-y-3">
 <div className="h-5 w-40 bg-slate-700/40 rounded animate-pulse" />
 <div className="h-3 w-full bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-5/6 bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-4/6 bg-slate-700/30 rounded animate-pulse" />
 </div>
 ) : selected ? (
 <>
 <div className="px-5 py-4 border-b border-slate-700/60 flex items-center justify-between">
 <h3 className="font-semibold text-slate-100">
 Session {selected.session_id.slice(0, 12)}...
 </h3>
 <button
 onClick={() => setSelected(null)}
 className="text-slate-400 hover:text-slate-200 transition-colors"
 >
 <svg className="h-5 w-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
 </svg>
 </button>
 </div>
 <div className="p-5 space-y-4">
 <div className="grid grid-cols-2 gap-4">
 <div>
 <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Attack Type</p>
 <p className="text-sm font-medium text-slate-200">{selected.attack_type}</p>
 </div>
 <div>
 <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Confidence</p>
 <p className="text-sm font-medium text-cyan-400">{(selected.confidence * 100).toFixed(1)}%</p>
 </div>
 {selected.file_name && (
 <div className="col-span-2">
 <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">File</p>
 <p className="text-sm text-slate-300">{selected.file_name}</p>
 </div>
 )}
 <div className="col-span-2">
 <p className="text-xs text-slate-500 uppercase tracking-wider mb-1">Timestamp</p>
 <p className="text-sm text-slate-300">{formatDate(selected.timestamp)}</p>
 </div>
 </div>
 {selected.mitigation_steps && selected.mitigation_steps.length > 0 && (
 <div>
 <p className="text-xs text-slate-500 uppercase tracking-wider mb-2">Mitigation Steps</p>
 <ul className="space-y-1.5">
 {selected.mitigation_steps.map((step, i) => (
 <li key={i} className="flex gap-2 text-sm text-slate-300">
 <svg className="h-4 w-4 text-green-400 shrink-0 mt-0.5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
 </svg>
 {step}
 </li>
 ))}
 </ul>
 </div>
 )}
 </div>
 </>
 ) : null}
 </Card>
 </div>
 </div>
 )}
 </div>
 </AppShell>
 );
}
