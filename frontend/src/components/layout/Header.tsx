"use client";

import { usePathname } from "next/navigation";
import { ShieldIcon, BellIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const PAGE_TITLES: Record<string, string> = {
	analyze: "Attack Analysis",
	history: "Analysis History",
	explain: "Model Explainability",
	about: "About NetSentinel",
	docs: "Documentation",
	faq: "Frequently Asked Questions",
};

export function Header() {
	const pathname = usePathname();
	const pageName = PAGE_TITLES[pathname?.slice(1) ?? ""] ?? "NetSentinel";

	return (
		<header className="h-16 flex items-center justify-between px-6 lg:px-8 border-b border-slate-800/60 bg-slate-950/60 backdrop-blur-sm">
			<div className="flex items-center gap-3">
				<div className="w-1 h-6 rounded-full bg-gradient-to-b from-cyan-400 to-blue-500 shadow-[0_0_8px_rgba(6,182,212,0.5)]" />
				<h1 className="text-base font-semibold text-slate-200 tracking-tight">
					{pageName}
				</h1>
			</div>
			<div className="flex items-center gap-2">
				<button
					type="button"
					className="relative p-2 rounded-lg hover:bg-slate-800/60 text-slate-400 hover:text-cyan-400 transition-colors"
					aria-label="Notifications"
				>
					<BellIcon className="w-[18px] h-[18px]" />
					<span className="absolute top-1.5 right-1.5 w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-[0_0_6px_rgba(6,182,212,0.7)]" />
				</button>
				<div className="p-2 rounded-lg hover:bg-slate-800/60 text-slate-400 hover:text-slate-200 transition-colors cursor-pointer">
					<ShieldIcon size={18} />
				</div>
			</div>
		</header>
	);
}
