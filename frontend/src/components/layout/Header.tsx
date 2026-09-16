"use client";

import { usePathname } from "next/navigation";
import Link from "next/link";
import { ShieldIcon, ActivityIcon, ExternalLinkIcon } from "@/lib/icons";

const PAGE_TITLES: Record<string, { title: string; subtitle: string; tag: string }> = {
	analyze: {
		title: "THREAT ANALYSIS CONSOLE",
		subtitle: "Live PCAP & Flow Feature Extraction with World Model Multi-Stage Forecasting",
		tag: "LIVE_INSPECTOR",
	},
	history: {
		title: "SESSION HISTORY & AUDIT",
		subtitle: "Historical telemetry records, classification logs, and MITRE mapping archives",
		tag: "AUDIT_LOGS",
	},
	explain: {
		title: "EXPLAINABLE AI ENGINE (XAI)",
		subtitle: "SHAP feature attribution waterfalls & LIME local perturbation reasoning",
		tag: "MODEL_INTERPRET",
	},
	about: {
		title: "NETSENTINEL ARCHITECTURE",
		subtitle: "Deep state dynamics, world model design, and dual-pass inference pipeline",
		tag: "CORE_SPECS",
	},
	docs: {
		title: "DEVELOPER & SOC DOCUMENTATION",
		subtitle: "46 flow feature definitions, REST API reference, and deployment blueprints",
		tag: "DOCS_V2",
	},
	faq: {
		title: "THREAT INTELLIGENCE FAQ",
		subtitle: "Operational guidelines, false-positive thresholds, and model training datasets",
		tag: "KNOWLEDGE_BASE",
	},
};

export function Header() {
	const pathname = usePathname();
	const key = pathname?.slice(1) || "analyze";
	const info = PAGE_TITLES[key] || {
		title: "NETSENTINEL PLATFORM",
		subtitle: "Autonomous Network Threat Forecasting & Attack Neutralization",
		tag: "SYSTEM",
	};

	return (
		<header className="h-auto lg:h-16 flex items-center justify-between px-4 sm:px-6 lg:px-8 border-b border-white/10 bg-[#05080f]/90 backdrop-blur-md select-none sticky top-0 z-40">
			{/* Breadcrumbs & Title */}
			<div className="flex items-center gap-3 lg:gap-4 py-2 lg:py-0">
				<div className="hidden md:flex items-center gap-2 font-mono text-[10px] lg:text-[11px] text-zinc-400 uppercase tracking-widest border-r border-white/10 pr-3 lg:pr-4 shrink-0">
					<span>NETSENTINEL</span>
					<span className="text-zinc-600">//</span>
					<span className="text-zinc-300">{info.tag}</span>
				</div>

				<div className="flex flex-col min-w-0">
					<h1 className="text-xs sm:text-sm font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif] uppercase truncate max-w-[200px] sm:max-w-[300px] lg:max-w-[500px]">
						{info.title}
					</h1>
					<p className="hidden lg:block text-[11px] font-mono text-zinc-400 truncate max-w-xl">
						{info.subtitle}
					</p>
				</div>
			</div>

			{/* Status & Quick CTAs */}
			<div className="flex items-center gap-2 lg:gap-3 shrink-0">
				{/* Live Status Beacon */}
				<div className="hidden sm:flex items-center gap-2 px-2 py-1 bg-black/60 border border-white/10 font-mono text-[10px]">
					<span className="relative flex h-2 w-2">
						<span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75" />
						<span className="relative inline-flex rounded-full h-2 w-2 bg-emerald-500" />
					</span>
					<span className="text-zinc-300 tracking-wider">PIPELINE READY</span>
				</div>

				<Link
					href="/"
					className="flex items-center gap-1.5 px-2.5 py-1.5 lg:px-3 bg-[#c81b1c] hover:bg-[#b01617] text-white font-mono text-[10px] lg:text-xs tracking-wider transition-colors"
				>
					<span className="hidden sm:inline">STAGE</span>
					<ExternalLinkIcon size={12} />
				</Link>
			</div>
		</header>
	);
}
