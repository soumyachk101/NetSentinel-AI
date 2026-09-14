"use client";

import { motion } from "framer-motion";
import { AlertIcon as AlertTriangleIcon, ShieldIcon as ShieldCheckIcon } from "@/lib/icons";
import { cn, formatPercent } from "@/lib/utils";

export function StatusIndicator({
 status = "online",
 label,
 variant = "inline",
}: {
 status: "online" | "offline" | "processing" | "error";
 label?: string;
 variant?: "inline" | "card";
}) {
 const colors: Record<string, string> = {
 online: "bg-emerald-500 shadow-[0_0_8px_rgba(34,197,94,0.4)]",
 offline: "bg-slate-500",
 processing: "bg-cyan-500 animate-pulse",
 error: "bg-red-500 shadow-[0_0_8px_rgba(239,68,68,0.4)]",
 };

 const textColors: Record<string, string> = {
 online: "text-emerald-400",
 offline: "text-slate-400",
 processing: "text-cyan-400",
 error: "text-red-400",
 };

 const displayLabel = label ?? status;

 if (variant === "card") {
 return (
 <div className="flex items-center gap-3 rounded-lg border border-slate-700/60 bg-slate-800/40 px-4 py-3">
 <div className="relative">
 <span className={cn("block h-2.5 w-2.5 rounded-full", colors[status])} />
 {status === "processing" && (
 <span className="absolute inset-0 rounded-full bg-cyan-400/40 animate-ping" />
 )}
 </div>
 <span className={cn("text-sm font-medium", textColors[status])}>{displayLabel}</span>
 </div>
 );
 }

 return (
 <div className="flex items-center gap-2">
 <span className="relative flex h-2 w-2">
 {status === "processing" && (
 <span className="absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75 animate-ping" />
 )}
 <span className={cn("relative inline-flex rounded-full h-2 w-2", colors[status])} />
 </span>
 <span className={cn("text-xs font-medium", textColors[status])}>{displayLabel}</span>
 </div>
 );
}
