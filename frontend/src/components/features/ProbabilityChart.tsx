"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

export function ProbabilityChart({
	probabilities,
	data,
}: {
	probabilities?: Record<string, number>;
	data?: Array<{ label: string; probability: number }>;
}) {
	// Support both object dictionary or array format
	let items: Array<{ label: string; probability: number }> = [];
	if (probabilities && typeof probabilities === "object") {
		items = Object.entries(probabilities).map(([label, probability]) => ({
			label,
			probability,
		}));
	} else if (Array.isArray(data)) {
		items = data;
	}

	// Sort highest probability first
	items.sort((a, b) => b.probability - a.probability);

	return (
		<div className="border border-white/10 bg-black/70 p-5 font-['Space_Grotesk',sans-serif]">
			<div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4">
				<h3 className="text-xs font-bold text-white uppercase tracking-widest flex items-center gap-2">
					<span className="w-2 h-2 bg-[#c81b1c]" />
					ATTACK VECTOR PROBABILITY DISTRIBUTION
				</h3>
				<span className="font-mono text-[10px] text-zinc-400">SOFTMAX CONFIDENCE</span>
			</div>

			<div className="space-y-3">
				{items.map((item, idx) => {
					const pct = Math.round(item.probability * 100);
					const isTop = idx === 0 && pct > 50;

					return (
						<motion.div
							key={item.label}
							initial={{ opacity: 0, x: -10 }}
							animate={{ opacity: 1, x: 0 }}
							transition={{ delay: idx * 0.05 }}
							className="space-y-1"
						>
							<div className="flex items-center justify-between font-mono text-xs">
								<span className={cn(isTop ? "text-white font-bold" : "text-zinc-300")}>
									{item.label}
								</span>
								<span
									className={cn(
										"font-bold",
										isTop ? "text-[#c81b1c]" : "text-zinc-400"
									)}
								>
									{pct}%
								</span>
							</div>

							<div className="h-1.5 bg-white/10 overflow-hidden">
								<motion.div
									initial={{ width: 0 }}
									animate={{ width: `${pct}%` }}
									transition={{ duration: 0.6, delay: idx * 0.05, ease: "easeOut" }}
									className={cn("h-full", isTop ? "bg-[#c81b1c]" : "bg-white/30")}
								/>
							</div>
						</motion.div>
					);
				})}
			</div>
		</div>
	);
}
