"use client";

import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

function getSeverity(attackType: string): string {
	const t = attackType.toLowerCase();
	if (t.includes("benign") || t.includes("normal")) return "benign";
	if (t.includes("ddos") || t.includes("dos")) return "high";
	if (t.includes("portscan") || t.includes("scan")) return "high";
	if (t.includes("bruteforce") || t.includes("brute")) return "critical";
	if (t.includes("webattack") || t.includes("xss") || t.includes("sql")) return "critical";
	if (t.includes("infiltration")) return "critical";
	if (t.includes("bot")) return "medium";
	return "medium";
}

export function AttackTypeCard({
	attackType,
	confidence,
	killChainStage,
}: {
	attackType: string;
	confidence: number;
	killChainStage: string;
}) {
	const severity = getSeverity(attackType);
	const radius = 48;
	const circumference = 2 * Math.PI * radius;
	const strokeDashoffset = circumference - (confidence ?? 0) * circumference;

	const isDanger = severity === "critical" || severity === "high";

	return (
		<motion.div
			initial={{ opacity: 0, y: 12 }}
			animate={{ opacity: 1, y: 0 }}
			transition={{ duration: 0.4 }}
			className={cn(
				"relative rounded-none border p-5 font-['Space_Grotesk',sans-serif] bg-black/70",
				isDanger ? "border-[#c81b1c]/40" : "border-white/15"
			)}
		>
			{/* Corner Crosshairs */}
			<div className="absolute top-1 left-1 font-mono text-[9px] text-zinc-600 select-none">+</div>
			<div className="absolute top-1 right-1 font-mono text-[9px] text-zinc-600 select-none">+</div>

			<div className="flex flex-col sm:flex-row items-center gap-5">
				{/* Circular Confidence Gauge */}
				<div className="relative flex-shrink-0">
					<svg width="110" height="110" viewBox="0 0 120 120" className="transform -rotate-90">
						<circle
							cx="60"
							cy="60"
							r={radius}
							fill="none"
							stroke="currentColor"
							strokeWidth="8"
							className="text-white/10"
						/>
						<circle
							cx="60"
							cy="60"
							r={radius}
							fill="none"
							stroke="currentColor"
							strokeWidth="8"
							strokeDasharray={circumference}
							strokeDashoffset={strokeDashoffset}
							strokeLinecap="square"
							className={cn(
								"transition-all duration-1000 ease-out",
								isDanger ? "text-[#c81b1c]" : "text-emerald-400"
							)}
						/>
					</svg>
					<div className="absolute inset-0 flex flex-col items-center justify-center">
						<span className="text-xl font-bold font-mono text-white">
							{Math.round((confidence ?? 0) * 100)}%
						</span>
						<span className="text-[9px] font-mono text-zinc-400 uppercase tracking-widest">
							CONFIDENCE
						</span>
					</div>
				</div>

				{/* Classification Meta */}
				<div className="flex-1 min-w-0 text-center sm:text-left">
					<p className="font-mono text-[10px] text-zinc-400 uppercase tracking-widest mb-1">
						PREDICTED ATTACK VECTOR
					</p>
					<h3 className="text-2xl font-bold tracking-tight text-white uppercase mb-2">
						{attackType}
					</h3>
					<div className="flex flex-wrap items-center justify-center sm:justify-start gap-2 font-mono text-[11px]">
						<span className="px-2 py-0.5 bg-white/[0.06] border border-white/15 text-zinc-200 uppercase">
							KILL CHAIN: {killChainStage}
						</span>
						<span
							className={cn(
								"px-2 py-0.5 border uppercase font-semibold",
								isDanger
									? "bg-[#c81b1c]/20 border-[#c81b1c] text-[#c81b1c]"
									: "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
							)}
						>
							[{severity.toUpperCase()} RISK]
						</span>
					</div>
				</div>
			</div>
		</motion.div>
	);
}
