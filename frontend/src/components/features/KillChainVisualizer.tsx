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
		<div className="border border-white/10 bg-black/70 p-3 sm:p-5 font-['Space_Grotesk',sans-serif] relative">
			{/* Top Bar */}
			<div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4 sm:mb-6">
				<div className="flex items-center gap-2">
					<span className="w-2 h-2 bg-[#c81b1c]" />
					<h3 className="text-[10px] sm:text-xs font-bold text-white uppercase tracking-widest">
						MITRE ATT&CK KILL CHAIN ESCALATION
					</h3>
				</div>
				<span className="font-mono text-[9px] sm:text-[10px] text-zinc-400">
					PHASE {activeIndex + 1} OF {stages.length} &bull; {stages[activeIndex]?.toUpperCase()}
				</span>
			</div>

			<div className="relative pt-3 pb-2">
				{/* Connecting Base Line */}
				<div className="hidden sm:block absolute top-5 left-5 right-5 h-[2px] bg-white/10" />

				{/* Active Progress Line */}
				<div
					className="hidden sm:block absolute top-5 left-5 h-[2px] bg-[#c81b1c] transition-all duration-700 shadow-[0_0_8px_rgba(200,27,28,0.8)]"
					style={{
						width: `calc(${(activeIndex / Math.max(stages.length - 1, 1)) * 100}% - 20px)`,
					}}
				/>

				<div className="flex flex-wrap sm:flex-nowrap items-start sm:items-center justify-between relative z-10 gap-y-3 sm:gap-y-0">
					{stages.map((stage, idx) => {
						const isCompleted = idx < activeIndex;
						const isActive = idx === activeIndex;

						return (
							<div key={stage} className="flex flex-col items-center text-center px-0.5 sm:px-1 flex-[0_0_14.28%] sm:flex-none">
								<div className="relative flex items-center justify-center">
									<div
										className={cn(
											"w-4 h-4 sm:w-5 sm:h-5 flex items-center justify-center font-mono text-[8px] sm:text-[9px] font-bold border transition-all duration-300",
											isCompleted
												? "border-[#c81b1c] bg-[#c81b1c] text-white"
												: isActive
												? "border-white bg-[#c81b1c] text-white shadow-[0_0_12px_rgba(200,27,28,0.9)] scale-110"
												: "border-white/20 bg-black text-zinc-300"
										)}
									>
										{idx + 1}
									</div>
								</div>

								<span
									className={cn(
										"font-mono text-[9px] sm:text-[10px] mt-1.5 sm:mt-3 tracking-tight transition-colors leading-tight",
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
