"use client";

import { motion } from "framer-motion";

const SEVERITY_CONFIG: Record<string, { color: string; bg: string; border: string; shadow: string }> = {
 benign: {
 color: "text-emerald-400",
 bg: "bg-emerald-500/10",
 border: "border-emerald-500/20",
 shadow: "shadow-[0_0_15px_rgba(34,197,94,0.15)]",
 },
 low: {
 color: "text-cyan-400",
 bg: "bg-cyan-500/10",
 border: "border-cyan-500/20",
 shadow: "shadow-[0_0_15px_rgba(6,182,212,0.15)]",
 },
 medium: {
 color: "text-amber-400",
 bg: "bg-amber-500/10",
 border: "border-amber-500/20",
 shadow: "shadow-[0_0_15px_rgba(245,158,11,0.15)]",
 },
 high: {
 color: "text-orange-400",
 bg: "bg-orange-500/10",
 border: "border-orange-500/20",
 shadow: "shadow-[0_0_15px_rgba(249,115,22,0.15)]",
 },
 critical: {
 color: "text-red-400",
 bg: "bg-red-500/10",
 border: "border-red-500/20",
 shadow: "shadow-[0_0_15px_rgba(239,68,68,0.15)]",
 },
};

function getSeverity(attackType: string): string {
 const t = attackType.toLowerCase();
 if (t.includes("benign") || t.includes("normal")) return "benign";
 if (t.includes("ddos") || t.includes("dos")) return "high";
 if (t.includes("portscan") || t.includes("scan")) return "high";
 if (t.includes("bruteforce") || t.includes("brute")) return "critical";
 if (t.includes("webattack") || t.includes("xss") || t.includes("sql")) return "critical";
 if (t.includes("infiltration")) return "critical";
 if (t.includes("bot")) return "medium";
 return "medium";
}

export function AttackTypeCard({
 attackType,
 confidence,
 killChainStage,
}: {
 attackType: string;
 confidence: number;
 killChainStage: string;
}) {
 const severity = getSeverity(attackType);
 const config = SEVERITY_CONFIG[severity] ?? SEVERITY_CONFIG.medium;
 const radius = 48;
 const circumference = 2 * Math.PI * radius;
 const strokeDashoffset = circumference - (confidence ?? 0) * circumference;

 return (
 <motion.div
 initial={{ opacity: 0, y: 12 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ duration: 0.4 }}
 className={cn(
 "relative overflow-hidden rounded-xl border p-6",
 config.border,
 config.bg,
 config.shadow
 )}
 >
 <div className="flex flex-col lg:flex-row items-start lg:items-center gap-6">
 {/* Circular confidence */}
 <div className="relative flex-shrink-0">
 <svg width="120" height="120" viewBox="0 0 120 120" className="transform -rotate-90">
 <circle
 cx="60"
 cy="60"
 r={radius}
 fill="none"
 stroke="currentColor"
 strokeWidth="8"
 className="text-slate-800"
 />
 <circle
 cx="60"
 cy="60"
 r={radius}
 fill="none"
 stroke="currentColor"
 strokeWidth="8"
 strokeDasharray={circumference}
 strokeDashoffset={strokeDashoffset}
 strokeLinecap="round"
 className={cn("transition-all duration-1000 ease-out", config.color)}
 />
 </svg>
 <div className="absolute inset-0 flex flex-col items-center justify-center">
 <span className={cn("text-2xl font-bold", config.color)}>
 {Math.round((confidence ?? 0) * 100)}%
 </span>
 <span className="text-[10px] text-slate-400 uppercase tracking-wider">Confidence</span>
 </div>
 </div>

 {/* Details */}
 <div className="flex-1 min-w-0">
 <p className="text-xs text-slate-400 uppercase tracking-wider mb-1">Detected Attack</p>
 <h3 className={cn("text-2xl font-bold mb-2", config.color)}>{attackType}</h3>
 <div className="flex flex-wrap items-center gap-3">
 <Badge variant="cyber">Kill Chain: {killChainStage}</Badge>
 <Badge variant={severity === "critical" || severity === "high" ? "danger" : severity === "medium" ? "warning" : "success"}>
 {severity.toUpperCase()} severity
 </Badge>
 </div>
 </div>
 </div>
 </motion.div>
 );
}

function Badge({ children, variant = "default" }: { children: React.ReactNode; variant?: string }) {
 const styles: Record<string, string> = {
 default: "bg-slate-800 text-slate-300 border border-slate-700",
 cyber: "bg-cyan-500/10 text-cyan-400 border border-cyan-500/20",
 danger: "bg-red-500/10 text-red-400 border border-red-500/20",
 warning: "bg-amber-500/10 text-amber-400 border border-amber-500/20",
 success: "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20",
 };
 return (
 <span className={cn("inline-flex items-center px-2.5 py-1 rounded-full text-xs font-medium", styles[variant] ?? styles.default)}>
 {children}
 </span>
 );
}
