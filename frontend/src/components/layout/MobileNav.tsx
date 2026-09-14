"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { ScanIcon, ClockIcon, ChartIcon, BookOpenIcon, HomeIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
	{ href: "/", label: "Stage", icon: HomeIcon },
	{ href: "/analyze", label: "Console", icon: ScanIcon },
	{ href: "/explain", label: "XAI", icon: ChartIcon },
	{ href: "/history", label: "History", icon: ClockIcon },
	{ href: "/docs", label: "Docs", icon: BookOpenIcon },
];

export function MobileNav() {
	const pathname = usePathname();

	return (
		<nav
			className={cn(
				"fixed inset-x-0 bottom-0 z-50 lg:hidden",
				"h-14 border-t border-white/10",
				"bg-[#05080f]/95 backdrop-blur-xl select-none"
			)}
			aria-label="Mobile"
		>
			<div className="flex items-center justify-around h-full px-2">
				{NAV_ITEMS.map((item) => {
					const Icon = item.icon;
					const active =
						item.href === "/"
							? pathname === "/"
							: pathname === item.href || (item.href !== "/analyze" && pathname.startsWith(item.href));

					return (
						<Link
							key={item.href}
							href={item.href}
							className={cn(
								"flex flex-col items-center justify-center gap-0.5 px-3 py-1 transition-colors relative",
								active ? "text-[#c81b1c]" : "text-zinc-400 hover:text-white"
							)}
						>
							{active && (
								<span className="absolute top-0 w-8 h-[2px] bg-[#c81b1c]" />
							)}
							<Icon size={18} />
							<span className="text-[10px] font-mono uppercase tracking-wider">{item.label}</span>
						</Link>
					);
				})}
			</div>
		</nav>
	);
}
