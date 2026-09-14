"use client";

import { motion } from "framer-motion";
import { useState } from "react";
import { CheckIcon, CopyIcon } from "@/lib/icons";

export function MitigationSteps({ steps }: { steps: string[] }) {
	const [copiedIdx, setCopiedIdx] = useState<number | null>(null);

	const copyStep = (text: string, idx: number) => {
		navigator.clipboard.writeText(text);
		setCopiedIdx(idx);
		setTimeout(() => setCopiedIdx(null), 2000);
	};

	return (
		<div className="border border-white/10 bg-black/70 p-5 font-['Space_Grotesk',sans-serif]">
			<div className="flex items-center justify-between border-b border-white/10 pb-3 mb-4">
				<h3 className="text-xs font-bold text-white uppercase tracking-widest flex items-center gap-2">
					<span className="w-2 h-2 bg-[#c81b1c]" />
					AUTOMATED SOC DEFENSE PLAYBOOK
				</h3>
				<span className="font-mono text-[10px] text-zinc-400">ACTIONABLE COUNTERMEASURES</span>
			</div>

			<div className="space-y-2.5">
				{steps.map((step, idx) => (
					<motion.div
						key={idx}
						initial={{ opacity: 0, x: -8 }}
						animate={{ opacity: 1, x: 0 }}
						transition={{ delay: idx * 0.06 }}
						className="flex items-start justify-between gap-3 p-3 border border-white/10 bg-black/40 hover:border-white/25 transition-colors group"
					>
						<div className="flex items-start gap-3 min-w-0">
							<span className="shrink-0 font-mono text-[11px] font-bold text-[#c81b1c] bg-[#c81b1c]/10 px-1.5 py-0.5 border border-[#c81b1c]/30 mt-0.5">
								0{idx + 1}
							</span>
							<p className="font-mono text-xs text-zinc-300 leading-relaxed pt-0.5">
								{step}
							</p>
						</div>

						<button
							type="button"
							onClick={() => copyStep(step, idx)}
							className="p-1 text-zinc-400 hover:text-white transition-colors shrink-0"
							title="Copy to clipboard"
						>
							{copiedIdx === idx ? (
								<CheckIcon size={14} className="text-emerald-400" />
							) : (
								<CopyIcon size={14} />
							)}
						</button>
					</motion.div>
				))}
			</div>
		</div>
	);
}
