"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

const DEFAULT_STAGES = [
	"Reconnaissance",
	"Initial Access",
	"Execution",
	"Persistence",
	"Command & Control",
	"Exfiltration",
	"Actions on Objectives",
];

export function KillChainVisualizer({
	currentStage = 0,
	stages = DEFAULT_STAGES,
	attackType,
}: {
	currentStage?: number | string;
	stages?: string[];
	attackType?: string;
}) {
	// If currentStage is a string, find its index in the stages array
	let activeIndex = 0;
	if (typeof currentStage === "string") {
		const lower = currentStage.toLowerCase();
		const idx = stages.findIndex((s) => lower.includes(s.toLowerCase()) || s.toLowerCase().includes(lower));
		activeIndex = idx !== -1 ? idx : (lower.includes("recon") ? 0 : lower.includes("initial") ? 1 : 6);
	} else if (typeof currentStage === "number") {
		activeIndex = currentStage;
	}

	return (
		<div className="border border-white/10 bg-black/70 p-5 font-['Space_Grotesk',sans-serif] relative">
			{/* Top Bar */}
			<div className="flex items-center justify-between border-b border-white/10 pb-3 mb-6">
				<div className="flex items-center gap-2">
					<span className="w-2 h-2 bg-[#c81b1c]" />
					<h3 className="text-xs font-bold text-white uppercase tracking-widest">
						MITRE ATT&CK KILL CHAIN ESCALATION
					</h3>
				</div>
				<span className="font-mono text-[10px] text-zinc-400">
					PHASE {activeIndex + 1} OF {stages.length} &bull; {stages[activeIndex]?.toUpperCase()}
				</span>
			</div>

			<div className="relative pt-3 pb-2">
				{/* Connecting Base Line */}
				<div className="absolute top-6 left-6 right-6 h-[2px] bg-white/10" />

				{/* Active Progress Line */}
				<div
					className="absolute top-6 left-6 h-[2px] bg-[#c81b1c] transition-all duration-700 shadow-[0_0_8px_rgba(200,27,28,0.8)]"
					style={{
						width: `calc(${(activeIndex / Math.max(stages.length - 1, 1)) * 100}% - 24px)`,
					}}
				/>

				<div className="flex items-start justify-between relative z-10">
					{stages.map((stage, idx) => {
						const isCompleted = idx < activeIndex;
						const isActive = idx === activeIndex;

						return (
							<div key={stage} className="flex flex-col items-center flex-1 text-center px-1">
								<motion.div
									initial={{ scale: 0.8, opacity: 0 }}
									animate={{ scale: 1, opacity: 1 }}
									transition={{ delay: idx * 0.05 }}
									className="relative flex items-center justify-center"
								>
									<div
										className={cn(
											"w-5 h-5 flex items-center justify-center font-mono text-[9px] font-bold border transition-all duration-300",
											isCompleted
												? "border-[#c81b1c] bg-[#c81b1c] text-white"
												: isActive
												? "border-white bg-[#c81b1c] text-white shadow-[0_0_12px_rgba(200,27,28,0.9)] scale-110"
												: "border-white/20 bg-black text-zinc-300"
										)}
									>
										{idx + 1}
									</div>
								</motion.div>

								<span
									className={cn(
										"font-mono text-[10px] mt-3 tracking-tight transition-colors line-clamp-2 max-w-[90px]",
										isActive
											? "text-white font-bold"
											: isCompleted
											? "text-zinc-200"
											: "text-zinc-400"
									)}
								>
									{stage}
								</span>
							</div>
						);
					})}
				</div>
			</div>
		</div>
	);
}
