"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function FeatureContributions({
 features,
}: {
 features: Array<{ feature: string; contribution: number; description?: string }>;
}) {
 const maxAbs = Math.max(...features.map((f) => Math.abs(f.contribution)), 0.01);

 return (
 <motion.div
 initial={{ opacity: 0, y: 12 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ duration: 0.4 }}
 className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm"
 >
 <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">
 Top Contributing Factors
 </h3>
 <div className="space-y-4">
 {features.map((f, idx) => {
 const isPositive = f.contribution >= 0;
 const pct = Math.round((Math.abs(f.contribution) / maxAbs) * 100);
 const barColor = isPositive ? "bg-emerald-500" : "bg-red-500";

 return (
 <motion.div
 key={f.feature}
 initial={{ opacity: 0, x: -8 }}
 animate={{ opacity: 1, x: 0 }}
 transition={{ delay: idx * 0.06 }}
 className="space-y-1"
 >
 <div className="flex items-center justify-between">
 <div className="flex items-center gap-2 min-w-0">
 <span className="text-sm text-slate-200 truncate">{f.feature}</span>
 {f.description && (
 <span className="text-[10px] text-slate-500 truncate hidden xl:inline">({f.description})</span>
 )}
 </div>
 <span className={cn("text-xs font-mono font-medium", isPositive ? "text-emerald-400" : "text-red-400")}>
 {isPositive ? "+" : ""}{f.contribution.toFixed(3)}
 </span>
 </div>
 <div className="h-1.5 bg-slate-800 rounded-full overflow-hidden">
 <motion.div
 initial={{ width: 0 }}
 animate={{ width: `${pct}%` }}
 transition={{ duration: 0.6, delay: idx * 0.06 }}
 className={cn("h-full rounded-full", barColor)}
 />
 </div>
 </motion.div>
 );
 })}
 </div>
 </motion.div>
 );
}
