"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function KillChainVisualizer({
 currentStage = 0,
 stages,
}: {
 currentStage: number;
 stages: string[];
}) {
 const nodeColors = ["#06b6d4", "#3b82f6", "#8b5cf6", "#f59e0b", "#f97316", "#ef4444", "#dc2626"];

 return (
 <motion.div
 initial={{ opacity: 0 }}
 animate={{ opacity: 1 }}
 className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm"
 >
 <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-6">
 Kill Chain Progress
 </h3>

 <div className="relative">
 {/* Connecting line */}
 <div className="absolute top-5 left-[calc(12.5%+8px)] right-[calc(12.5%+8px)] h-0.5 bg-slate-700" />

 {/* Active portion of line */}
 <div
 className="absolute top-5 left-[calc(12.5%+8px)] h-0.5 bg-gradient-to-r from-cyan-500 to-emerald-500 transition-all duration-700"
 style={{ width: `${(currentStage / Math.max(stages.length - 1, 1)) * 100}%` }}
 />

 <div className="flex items-start justify-between">
 {stages.map((stage, idx) => {
 const isCompleted = idx < currentStage;
 const isActive = idx === currentStage;
 const color = nodeColors[idx] ?? "#64748b";

 return (
 <div key={stage} className="flex flex-col items-center flex-1 relative">
 <motion.div
 initial={{ scale: 0.8, opacity: 0 }}
 animate={{ scale: 1, opacity: 1 }}
 transition={{ delay: idx * 0.08 }}
 className="relative z-10"
 >
 <div
 className={cn(
 "w-4 h-4 rounded-full border-2 transition-all duration-300",
 isCompleted ? "border-emerald-500 bg-emerald-500" :
 isActive ? `border-[${color}] animate-pulse shadow-[0_0_12px_${color}40]` :
 "border-slate-600 bg-slate-800"
 )}
 style={isActive ? { borderColor: color, boxShadow: `0 0 12px ${color}66` } : undefined}
 />
 {isActive && (
 <div
 className="absolute inset-0 rounded-full animate-ping opacity-40"
 style={{ backgroundColor: color }}
 />
 )}
 </motion.div>
 <p
 className={cn(
 "mt-2 text-[10px] text-center leading-tight max-w-[80px]",
 isCompleted ? "text-emerald-400" :
 isActive ? "text-slate-200 font-medium" :
 "text-slate-500"
 )}
 >
 {stage}
 </p>
 </div>
 );
 })}
 </div>
 </div>
 </motion.div>
 );
}
