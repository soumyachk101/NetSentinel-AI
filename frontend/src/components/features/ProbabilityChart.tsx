"use client";

import { motion } from "framer-motion";

export function ProbabilityChart({
 data,
}: {
 data: Array<{ label: string; probability: number }>;
}) {
 return (
 <motion.div
 initial={{ opacity: 0, y: 12 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ duration: 0.4, delay: 0.1 }}
 className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm"
 >
 <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">
 Probability Distribution
 </h3>
 <div className="space-y-3">
 {data.map((item, idx) => {
 const pct = Math.round(item.probability * 100);
 const barColor =
 pct >= 70 ? "bg-red-500" :
 pct >= 40 ? "bg-amber-500" :
 "bg-cyan-500";

 return (
 <motion.div
 key={item.label}
 initial={{ opacity: 0, x: -12 }}
 animate={{ opacity: 1, x: 0 }}
 transition={{ delay: idx * 0.06 }}
 className="space-y-1"
 >
 <div className="flex items-center justify-between text-sm">
 <span className="text-slate-300 truncate max-w-[180px]">{item.label}</span>
 <span className={cn(
 "text-xs font-mono font-medium",
 pct >= 70 ? "text-red-400" :
 pct >= 40 ? "text-amber-400" :
 "text-cyan-400"
 )}>
 {pct}%
 </span>
 </div>
 <div className="h-2 bg-slate-800 rounded-full overflow-hidden">
 <motion.div
 initial={{ width: 0 }}
 animate={{ width: `${pct}%` }}
 transition={{ duration: 0.7, delay: idx * 0.08, ease: "easeOut" }}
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

function cn(...classes: (string | undefined | false)[]) {
 return classes.filter(Boolean).join(" ");
}
