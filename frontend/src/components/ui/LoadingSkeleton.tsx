"use client";

import { useState } from "react";
import { type CSSProperties } from "react";
import { cn } from "@/lib/utils";

const shimmerBase = "relative overflow-hidden bg-slate-800";

function ShimmerBlock({ className, style }: { className?: string; style?: CSSProperties }) {
 return (
 <div className={cn(shimmerBase, "rounded", className)} style={style}>
 <div className="absolute inset-0 -translate-x-full animate-shimmer bg-gradient-to-r from-transparent via-slate-700/40 to-transparent" />
 </div>
 );
}

// --- Card Skeleton ---

export const LoadingSkeleton = CardSkeleton;

export function CardSkeleton({ className }: { className?: string }) {
 const [showAction] = useState(() => Math.random() > 0.5);
 return (
 <div
 className={cn(
 "rounded-lg border border-slate-700 bg-slate-900",
 className
 )}
 >
 <div className="px-5 py-4 border-b border-slate-700/60 space-y-2">
 <ShimmerBlock className="h-4 w-32" />
 <ShimmerBlock className="h-3 w-48" />
 </div>
 <div className="p-5 space-y-3">
 <ShimmerBlock className="h-3 w-full" />
 <ShimmerBlock className="h-3 w-5/6" />
 <ShimmerBlock className="h-3 w-4/6" />
 </div>
 {showAction && (
 <div className="px-5 py-3 border-t border-slate-700/60">
 <ShimmerBlock className="h-8 w-24 ml-auto" />
 </div>
 )}
 </div>
 );
}

export function CardSkeletonGrid({
 count = 3,
 className,
}: {
 count?: number;
 className?: string;
}) {
 return (
 <div
 className={cn(
 "grid gap-4",
 count <= 2
 ? "grid-cols-1 md:grid-cols-2"
 : "grid-cols-1 md:grid-cols-2 lg:grid-cols-3",
 className
 )}
 >
 {Array.from({ length: count }).map((_, i) => (
 <CardSkeleton key={i} />
 ))}
 </div>
 );
}

// --- Table Skeleton ---

interface TableSkeletonProps {
 rows?: number;
 columns?: number;
 className?: string;
}

export function TableSkeleton({
 rows = 5,
 columns = 4,
 className,
}: TableSkeletonProps) {
 return (
 <div
 className={cn(
 "rounded-lg border border-slate-700 bg-slate-900 overflow-hidden",
 className
 )}
 >
 {/* Header */}
 <div className="flex items-center border-b border-slate-700/60 bg-slate-800/50 px-4 py-3">
 {Array.from({ length: columns }).map((_, i) => (
 <div
 key={i}
 className={cn(
 "flex-1",
 i === 0 && "flex-[1.5]"
 )}
 >
 <ShimmerBlock className="h-3 w-3/4" />
 </div>
 ))}
 </div>
 {/* Rows */}
 <div className="divide-y divide-slate-800">
 {Array.from({ length: rows }).map((_, rowIndex) => (
 <div
 key={rowIndex}
 className="flex items-center px-4 py-3 gap-4"
 >
 {Array.from({ length: columns }).map((_, colIndex) => (
 <div
 key={colIndex}
 className={cn(
 "flex-1",
 colIndex === 0 && "flex-[1.5]"
 )}
 >
 <ShimmerBlock
 className={cn(
 "h-3",
 colIndex === 0 && "w-full",
 colIndex === 1 && "w-5/6",
 colIndex === 2 && "w-2/3",
 colIndex === 3 && "w-1/3"
 )}
 />
 </div>
 ))}
 </div>
 ))}
 </div>
 </div>
 );
}

// --- Chart Skeleton ---

interface ChartSkeletonProps {
 bars?: number;
 className?: string;
 style?: React.CSSProperties;
}

export function ChartSkeleton({
 bars = 5,
 className,
 style,
}: ChartSkeletonProps) {
 const barWidths = ["85%", "62%", "74%", "45%", "91%", "38%", "55%", "70%"];

 return (
 <div
 className={cn(
 "rounded-lg border border-slate-700 bg-slate-900 p-5 space-y-4",
 className
 )}
 style={style}
 >
 {/* Title area */}
 <div className="space-y-1.5">
 <ShimmerBlock className="h-4 w-40" />
 <ShimmerBlock className="h-3 w-56" />
 </div>

 {/* Bars */}
 <div className="space-y-3 pt-2">
 {Array.from({ length: bars }).map((_, i) => (
 <div key={i} className="space-y-1.5">
 <div className="flex items-center justify-between">
 <ShimmerBlock className="h-3 w-24" />
 <ShimmerBlock className="h-3 w-10" />
 </div>
 <ShimmerBlock
 className="h-2 rounded-full"
 style={{ width: barWidths[i % barWidths.length] }}
 />
 </div>
 ))}
 </div>
 </div>
 );
}

// --- Inline Skeleton Text ---

interface SkeletonTextProps {
 lines?: number;
 className?: string;
}

export function SkeletonText({
 lines = 3,
 className,
}: SkeletonTextProps) {
 const widths = ["100%", "85%", "70%", "90%", "60%", "75%"];

 return (
 <div className={cn("space-y-2", className)}>
 {Array.from({ length: lines }).map((_, i) => (
 <ShimmerBlock
 key={i}
 className="h-3"
 style={{ width: widths[i % widths.length] }}
 />
 ))}
 </div>
 );
}
