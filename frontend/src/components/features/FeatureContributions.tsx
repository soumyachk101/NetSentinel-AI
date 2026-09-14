"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function FeatureContributions({
	features,
	attackType,
}: {
	features: Array<{ feature: string; contribution: number; description?: string }>;
	attackType?: string;
}) {
	const maxAbs = Math.max(...features.map((f) => Math.abs(f.contribution)), 0.01);

	return (
		<div className="border border-white/10 bg-black/70 p-5 font-['Space_Grotesk',sans-serif]">
			<div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4">
				<h3 className="text-xs font-bold text-white uppercase tracking-widest flex items-center gap-2">
					<span className="w-2 h-2 bg-[#c81b1c]" />
					FEATURE ATTRIBUTION WATERFALL (SHAP / LIME)
				</h3>
				<span className="font-mono text-[10px] text-zinc-400">TELEMETRY IMPACT</span>
			</div>

			<div className="space-y-3.5">
				{features.map((f, idx) => {
					const isPositive = f.contribution >= 0;
					const pct = Math.round((Math.abs(f.contribution) / maxAbs) * 100);

					return (
						<motion.div
							key={f.feature}
							initial={{ opacity: 0, x: -8 }}
							animate={{ opacity: 1, x: 0 }}
							transition={{ delay: idx * 0.05 }}
							className="space-y-1"
						>
							<div className="flex items-center justify-between font-mono text-xs">
								<div className="flex items-center gap-2 min-w-0">
									<span className="text-zinc-200 truncate font-semibold">{f.feature}</span>
									{f.description && (
										<span className="text-[10px] text-zinc-400 truncate hidden xl:inline">
											// {f.description}
										</span>
									)}
								</div>
								<span
									className={cn(
										"font-mono text-xs font-bold",
										isPositive ? "text-[#c81b1c]" : "text-emerald-400"
									)}
								>
									{isPositive ? "+" : ""}
									{f.contribution.toFixed(3)}
								</span>
							</div>

							<div className="h-1.5 bg-white/10 overflow-hidden">
								<motion.div
									initial={{ width: 0 }}
									animate={{ width: `${pct}%` }}
									transition={{ duration: 0.6, delay: idx * 0.05 }}
									className={cn("h-full", isPositive ? "bg-[#c81b1c]" : "bg-emerald-500")}
								/>
							</div>
						</motion.div>
					);
				})}
			</div>
		</div>
	);
}
