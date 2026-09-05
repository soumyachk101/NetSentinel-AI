"use client";

import { type ReactNode, useState, useCallback } from "react";
import { cn } from "@/lib/utils";

interface FeatureBarProps {
 name: string;
 value: number;
 direction: "positive" | "negative";
 className?: string;
}

export function FeatureBar({
 name,
 value,
 direction,
 className,
}: FeatureBarProps) {
 const percentage = Math.min(Math.max(value * 100, 0), 100);
 const isPositive = direction === "positive";

 return (
 <div className={cn("w-full", className)}>
 <div className="flex items-center justify-between mb-1">
 <span className="text-sm text-slate-300 truncate max-w-[60%]" title={name}>
 {name}
 </span>
 <span
 className={cn(
 "text-xs font-mono font-medium tabular-nums",
 isPositive ? "text-emerald-400" : "text-red-400"
 )}
 >
 {isPositive ? "+" : "-"}
 {percentage.toFixed(1)}%
 </span>
 </div>
 <div className="h-2 w-full overflow-hidden rounded-full bg-slate-800">
 <div
 className={cn(
 "h-full rounded-full transition-all duration-700 ease-out",
 isPositive ? "bg-emerald-500" : "bg-red-500"
 )}
 style={{ width: `${percentage}%` }}
 />
 </div>
 </div>
 );
}

interface FeatureBarGroupProps {
 features: Array<{ name: string; value: number; direction: "positive" | "negative" }>;
 className?: string;
}

export function FeatureBarGroup({
 features,
 className,
}: FeatureBarGroupProps) {
 return (
 <div className={cn("w-full space-y-3", className)}>
 {features.map((feature) => (
 <FeatureBar
 key={feature.name}
 name={feature.name}
 value={feature.value}
 direction={feature.direction}
 />
 ))}
 </div>
 );
}
