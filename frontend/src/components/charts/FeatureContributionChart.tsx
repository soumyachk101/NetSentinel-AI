"use client";

import { AnalysisResponse, FeatureContribution } from "../../types";
import { Card } from "../ui/Card";

interface FeatureContributionChartProps {
 topFeatures: FeatureContribution[];
}

export function FeatureContributionChart({
 topFeatures,
}: FeatureContributionChartProps) {
 const sorted = [...topFeatures].sort((a, b) => Math.abs(b.contribution) - Math.abs(a.contribution));
 const maxAbs = Math.max(...sorted.map((f) => Math.abs(f.contribution)), 0.001);

 return (
 <Card title="Top Feature Contributions" subtitle="Impact on prediction">
 <div className="space-y-2.5">
 {sorted.map((feat) => {
 const pct = (Math.abs(feat.contribution) / maxAbs) * 100;
 const isAttack =
 feat.contribution > 0;
 return (
 <div key={feat.feature}>
 <div className="flex justify-between text-xs mb-0.5">
 <span className="font-medium text-gray-700 dark:text-gray-200 truncate mr-2">
 {feat.feature}
 </span>
 <span
 className={`tabular-nums font-semibold ${
 isAttack
 ? "text-red-600 dark:text-red-400"
 : "text-green-600 dark:text-green-400"
 }`}
 >
 {feat.contribution > 0 ? "+" : ""}
 {(feat.contribution * 100).toFixed(1)}%
 </span>
 </div>
 <div className="h-2 w-full bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
 <div
 className={`h-full rounded-full transition-all duration-500 ${
 isAttack
 ? "bg-red-600 dark:bg-red-500"
 : "bg-green-600 dark:bg-green-500"
 }`}
 style={{ width: `${pct}%`, marginLeft: isAttack ? "50%" : "auto" }}
 />
 </div>
 {feat.description && (
 <p className="text-[11px] text-gray-500 dark:text-gray-400 mt-0.5">
 {feat.description}
 </p>
 )}
 </div>
 );
 })}
 </div>
 </Card>
 );
}
