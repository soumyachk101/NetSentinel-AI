"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import {
	ScanIcon,
	ClockIcon,
	ChartIcon,
	BookOpenIcon,
	HelpCircleIcon,
	ActivityIcon,
	ExternalLinkIcon,
} from "@/lib/icons";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
	{ href: "/analyze", label: "Threat Console", code: "01", icon: ScanIcon, description: "Real-time attack forecasting" },
	{ href: "/explain", label: "Model XAI", code: "02", icon: ChartIcon, description: "SHAP & LIME interpretability" },
	{ href: "/history", label: "Flow History", code: "03", icon: ClockIcon, description: "Historical session logs" },
	{ href: "/docs", label: "Architecture", code: "04", icon: BookOpenIcon, description: "World models & 46 features" },
	{ href: "/about", label: "About System", code: "05", icon: ActivityIcon, description: "NetSentinel AI platform" },
	{ href: "/faq", label: "FAQ / Intel", code: "06", icon: HelpCircleIcon, description: "Threat intel & guide" },
];

export default function Sidebar() {
	const pathname = usePathname();

	return (
		<aside className="fixed inset-y-0 left-0 z-50 hidden lg:flex w-[280px] flex-col bg-[#05080f] border-r border-white/10 select-none">
			{/* Top subtle hairline highlight */}
			<div className="h-[2px] w-full bg-gradient-to-r from-transparent via-[#c81b1c] to-transparent shrink-0" />

			{/* Brand Header */}
			<div className="flex items-center gap-3.5 px-6 py-5 border-b border-white/[0.08]">
				<Link href="/" className="flex items-center gap-3 group" title="Return to Landing Page">
					<div className="w-8 h-8 flex items-center justify-center shrink-0 border border-white/20 bg-black group-hover:border-[#c81b1c] transition-colors">
						<svg
							className="w-5 h-5 text-white group-hover:text-[#c81b1c] transition-colors"
							viewBox="0 0 46 46"
							fill="none"
							stroke="currentColor"
							strokeWidth="3"
							strokeLinecap="square"
							strokeLinejoin="miter"
						>
							<g transform="rotate(0 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
							<g transform="rotate(90 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
							<g transform="rotate(180 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
							<g transform="rotate(270 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
						</svg>
					</div>
					<div className="flex flex-col min-w-0">
						<div className="flex items-center gap-1.5">
							<span className="text-sm font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif]">
								NETSENTINEL
							</span>
							<span className="text-[9px] font-mono px-1 py-[2px] bg-[#c81b1c] text-white tracking-widest uppercase">
								AI
							</span>
						</div>
						<span className="text-[10px] font-mono tracking-[0.2em] text-zinc-400 uppercase">
							DEFENSE CONSOLE
						</span>
					</div>
				</Link>
			</div>

			{/* Section Header */}
			<div className="px-6 pt-5 pb-2 flex items-center justify-between">
				<span className="text-[10px] font-mono uppercase tracking-[0.22em] text-zinc-400">
					OPERATIONAL MODULES
				</span>
				<span className="w-1.5 h-1.5 bg-[#c81b1c] animate-ping" />
			</div>

			{/* Navigation List */}
			<nav className="flex-1 overflow-y-auto px-3 py-1 space-y-1" aria-label="Main">
				{NAV_ITEMS.map((item) => {
					const active =
						pathname === item.href ||
						(item.href !== "/analyze" && pathname.startsWith(item.href));
					const Icon = item.icon;

					return (
						<Link key={item.href} href={item.href}>
							<div
								className={cn(
									"group relative flex items-center justify-between px-3.5 py-2.5 transition-all text-xs border border-transparent",
									active
										? "bg-white/[0.05] border-white/10 text-white font-medium shadow-[inset_0_1px_0_rgba(255,255,255,0.1)]"
										: "text-zinc-300 hover:text-white hover:bg-white/[0.03] hover:border-white/[0.06]"
								)}
							>
								{/* Left Sharp Edge Indicator */}
								{active && (
									<div className="absolute left-0 top-0 bottom-0 w-[3px] bg-[#c81b1c]" />
								)}

								<div className="flex items-center gap-3">
									<Icon
										size={16}
										className={cn(
											"transition-colors",
											active ? "text-[#c81b1c]" : "text-zinc-400 group-hover:text-zinc-200"
										)}
									/>
									<div className="flex flex-col">
										<span className="font-['Space_Grotesk',sans-serif] tracking-wide text-xs">
											{item.label}
										</span>
									</div>
								</div>

								<span
									className={cn(
										"font-mono text-[10px] tracking-wider",
										active ? "text-[#c81b1c]" : "text-zinc-400 group-hover:text-zinc-300"
									)}
								>
									[{item.code}]
								</span>
							</div>
						</Link>
					);
				})}
			</nav>

			{/* Bottom Telemetry & Status HUD */}
			<div className="p-4 m-3 border border-white/10 bg-black/60 font-mono text-[11px] space-y-2">
				<div className="flex items-center justify-between text-zinc-400 text-[10px]">
					<span>SYSTEM STATUS</span>
					<span className="flex items-center gap-1.5 text-emerald-400">
						<span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse" />
						ARMED
					</span>
				</div>
				<div className="h-px bg-white/10" />
				<div className="space-y-1 text-zinc-400 text-[10px]">
					<div className="flex justify-between">
						<span className="text-zinc-400">CORE ENGINE:</span>
						<span className="text-zinc-200">LSTM+Trans</span>
					</div>
					<div className="flex justify-between">
						<span className="text-zinc-400">INFERENCE:</span>
						<span className="text-zinc-200">&lt;180ms</span>
					</div>
					<div className="flex justify-between">
						<span className="text-zinc-400">TEST SUITE:</span>
						<span className="text-emerald-400">42/42 PASS</span>
					</div>
				</div>

				<div className="pt-2">
					<Link
						href="/"
						className="flex items-center justify-between px-2.5 py-1.5 bg-white/[0.04] hover:bg-[#c81b1c] hover:text-white text-zinc-300 text-[10px] border border-white/10 transition-colors uppercase tracking-wider"
					>
						<span>Return to Stage</span>
						<ExternalLinkIcon size={11} />
					</Link>
				</div>
			</div>
		</aside>
	);
}
