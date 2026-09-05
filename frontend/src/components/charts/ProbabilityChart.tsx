"use client";

import { AnalysisResponse } from "../../types";
import { Card } from "../ui/Card";

interface ProbabilityChartProps {
 result: AnalysisResponse;
}

export function ProbabilityChart({ result }: ProbabilityChartProps) {
 const entries = Object.entries(result.probability_distribution).sort(
 (a, b) => b[1] - a[1]
 );
 const max = Math.max(...entries.map(([, v]) => v));

 return (
 <Card title="Probability Distribution" subtitle="Class probabilities">
 <div className="space-y-2.5">
 {entries.map(([label, value]) => {
 const pct = (value * 100).toFixed(1);
 const width = max > 0 ? (value / max) * 100 : 0;
 const isTop = value === max;
 return (
 <div key={label}>
 <div className="flex justify-between text-xs mb-0.5">
 <span
 className={`font-medium truncate ${
 isTop
 ? "text-gray-900 dark:text-white"
 : "text-gray-600 dark:text-gray-300"
 }`}
 >
 {label}
 </span>
 <span className="text-gray-500 dark:text-gray-400 tabular-nums">
 {pct}%
 </span>
 </div>
 <div className="h-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
 <div
 className={`h-full rounded-full transition-all duration-500 ${
 isTop
 ? "bg-blue-600 dark:bg-blue-500"
 : "bg-blue-300 dark:bg-blue-700"
 }`}
 style={{ width: `${width}%` }}
 />
 </div>
 </div>
 );
 })}
 </div>
 </Card>
 );
}
