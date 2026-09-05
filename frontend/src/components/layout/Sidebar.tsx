"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import { ShieldIcon, ActivityIcon, ScanIcon, ClockIcon, ChartIcon, LockIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
	{ href: "/analyze", label: "Analyze", icon: ScanIcon, description: "Attack forecasting" },
	{ href: "/history", label: "History", icon: ClockIcon, description: "Past analyses" },
	{ href: "/explain", label: "Explain", icon: ChartIcon, description: "Model reasoning" },
	{ href: "/about", label: "Settings", icon: LockIcon, description: "Configuration" },
];

const SIDEBAR_VERSION = "v2.4.1";

export default function Sidebar() {
	const pathname = usePathname();

	return (
		<aside className="fixed inset-y-0 left-0 z-50 hidden lg:flex w-[280px] flex-col bg-slate-950/80 backdrop-blur-xl border-r border-slate-800">
			{/* Top gradient accent line */}
			<div className="h-[1px] w-full bg-gradient-to-r from-cyan-500 via-blue-500 to-purple-500 shrink-0" />

			{/* Brand */}
			<div className="flex items-center gap-3 px-5 py-5">
				<div className="relative shrink-0">
					<ShieldIcon className="w-8 h-8" />
					<div className="absolute inset-0 w-8 h-8 rounded-full bg-cyan-500/20 blur-md -z-10" />
				</div>
				<div className="flex flex-col min-w-0">
					<span className="text-base font-bold text-slate-100 tracking-tight">
						NetSentinel
					</span>
					<span className="text-[11px] font-medium uppercase tracking-[0.15em] text-slate-500">
						SOC Command Center
					</span>
				</div>
			</div>

			{/* Separator */}
			<div className="mx-4 h-px bg-gradient-to-r from-transparent via-slate-700/60 to-transparent" />

			{/* Navigation */}
			<nav className="mt-3 flex-1 overflow-y-auto px-3" aria-label="Main">
				<ul className="flex flex-col gap-0.5">
					{NAV_ITEMS.map((item) => {
						const active = pathname === item.href;
						const Icon = item.icon;
						return (
							<li key={item.href}>
								<Link href={item.href}>
									<motion.div
										whileHover={{ scale: 1.02 }}
										whileTap={{ scale: 0.98 }}
										transition={{
											type: "spring",
											stiffness: 400,
											damping: 25,
											mass: 0.6,
										}}
										className={cn(
											"relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-150",
											active
												? "bg-cyan-500/10 text-cyan-400"
												: "text-slate-400 hover:bg-slate-800/80 hover:text-slate-200"
										)}
										aria-current={active ? "page" : undefined}
									>
										{/* Active left border accent */}
										{active && (
											<motion.div
												layoutId="sidebar-active-indicator"
												className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-5 rounded-r-full bg-cyan-400 shadow-[0_0_8px_rgba(6,182,212,0.5)]"
												transition={{ type: "spring", stiffness: 350, damping: 30 }}
											/>
										)}

										<span
											className={cn(
												"flex items-center justify-center shrink-0 transition-colors duration-150",
												active && "text-cyan-400"
											)}
										>
											<Icon className="w-5 h-5" />
										</span>

										<div className="flex flex-col min-w-0">
											<span className="leading-tight">{item.label}</span>
											<span
												className={cn(
													"text-[11px] leading-tight transition-colors duration-150",
													active ? "text-cyan-500/70" : "text-slate-600"
												)}
											>
												{item.description}
											</span>
										</div>

										{/* Active glow background */}
										{active && (
											<motion.div
												layoutId="sidebar-active-glow"
												className="absolute inset-0 rounded-lg bg-cyan-500/[0.06] -z-10"
												transition={{ type: "spring", stiffness: 350, damping: 30 }}
											/>
										)}
									</motion.div>
								</Link>
							</li>
						);
					})}
				</ul>
			</nav>

			{/* Bottom section */}
			<div className="shrink-0">
				{/* Separator */}
				<div className="mx-4 h-px bg-gradient-to-r from-transparent via-slate-700/60 to-transparent" />

				{/* System status */}
				<div className="px-5 py-3.5 flex items-center justify-between">
					<div className="flex items-center gap-2">
						<span className="relative flex h-2 w-2">
							<span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-emerald-400 opacity-60" />
							<span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500 shadow-[0_0_6px_rgba(34,197,94,0.5)]" />
						</span>
						<span className="text-xs font-medium text-slate-400">
							System Online
						</span>
					</div>
					<span className="text-[11px] font-mono text-slate-600">
						{SIDEBAR_VERSION}
					</span>
				</div>
			</div>
		</aside>
	);
}
