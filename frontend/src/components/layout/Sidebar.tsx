"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { motion } from "framer-motion";
import {
	ShieldIcon,
	ScanIcon,
	ClockIcon,
	ChartIcon,
	BookOpenIcon,
	HelpCircleIcon,
} from "@/lib/icons";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
	{ href: "/analyze", label: "Dashboard", icon: ScanIcon, description: "Attack forecasting" },
	{ href: "/history", label: "History", icon: ClockIcon, description: "Past analyses" },
	{ href: "/explain", label: "Explainability", icon: ChartIcon, description: "Model reasoning" },
	{ href: "/about", label: "About", icon: ShieldIcon, description: "Platform info" },
	{ href: "/docs", label: "Docs", icon: BookOpenIcon, description: "Documentation" },
	{ href: "/faq", label: "FAQ", icon: HelpCircleIcon, description: "Common questions" },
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
					<div className="absolute inset-0 w-8 h-8 rounded-full bg-cyan-500/30 blur-md -z-10" />
					<div className="w-8 h-8 rounded-lg bg-gradient-to-br from-cyan-400 to-blue-500 flex items-center justify-center shadow-[0_0_18px_rgba(6,182,212,0.45)]">
						<ShieldIcon className="w-5 h-5 text-slate-950" />
					</div>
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
				<p className="px-3 mb-2 text-[10px] font-semibold uppercase tracking-[0.18em] text-slate-600">
					Navigation
				</p>
				<ul className="flex flex-col gap-0.5">
					{NAV_ITEMS.map((item) => {
						const active =
							pathname === item.href ||
							(item.href !== "/analyze" && pathname.startsWith(item.href));
						const Icon = item.icon;
						return (
							<li key={item.href}>
								<Link href={item.href}>
									<motion.div
										whileHover={{ x: 2 }}
										whileTap={{ scale: 0.98 }}
										transition={{
											type: "spring",
											stiffness: 400,
											damping: 25,
											mass: 0.6,
										}}
										className={cn(
											"relative flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-all duration-150 group",
											active
												? "bg-cyan-500/10 text-cyan-300"
												: "text-slate-400 hover:bg-slate-800/80 hover:text-slate-100 hover:shadow-[0_0_18px_rgba(6,182,212,0.18)]"
										)}
										aria-current={active ? "page" : undefined}
									>
										{/* Active left border accent */}
										{active && (
											<motion.div
												layoutId="sidebar-active-indicator"
												className="absolute left-0 top-1/2 -translate-y-1/2 w-[3px] h-6 rounded-r-full bg-cyan-400 shadow-[0_0_10px_rgba(6,182,212,0.7)]"
												transition={{ type: "spring", stiffness: 350, damping: 30 }}
											/>
										)}

										<span
											className={cn(
												"flex items-center justify-center shrink-0 transition-all duration-150",
												active
													? "text-cyan-400"
													: "text-slate-500 group-hover:text-cyan-400"
											)}
										>
											<Icon className="w-[18px] h-[18px]" />
										</span>

										<span className="leading-tight">{item.label}</span>

										{/* Active glow */}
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
							<span className="relative inline-flex h-2 w-2 rounded-full bg-emerald-500 shadow-[0_0_6px_rgba(34,197,94,0.6)]" />
						</span>
						<span className="text-xs font-medium text-slate-300">
							All Systems Operational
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
