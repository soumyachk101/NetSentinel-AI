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
		<Card title="TOP FEATURE CONTRIBUTIONS" subtitle="Impact on prediction">
			<div className="space-y-3">
				{sorted.map((feat) => {
					const pct = (Math.abs(feat.contribution) / maxAbs) * 100;
					const isAttack = feat.contribution > 0;
					return (
						<div key={feat.feature}>
							<div className="flex justify-between text-xs mb-1">
								<span className="font-mono text-zinc-300 truncate mr-2">
									{feat.feature}
								</span>
								<span
									className={`font-mono tabular-nums font-bold ${
										isAttack
											? "text-[#c81b1c]"
											: "text-emerald-400"
									}`}
								>
									{isAttack ? "+" : ""}
									{(feat.contribution * 100).toFixed(1)}%
								</span>
							</div>
							<div className="h-2 w-full bg-white/[0.06] overflow-hidden">
								<div
									className={`h-full transition-all duration-500 ${
										isAttack
											? "bg-[#c81b1c]"
											: "bg-emerald-500"
									}`}
									style={{ width: `${pct}%`, marginLeft: isAttack ? "auto" : "0" }}
								/>
							</div>
							{feat.description && (
								<p className="text-[11px] font-mono text-zinc-500 mt-0.5">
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
