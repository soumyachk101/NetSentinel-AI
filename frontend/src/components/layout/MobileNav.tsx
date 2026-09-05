"use client";

import { usePathname } from "next/navigation";
import { ScanIcon, ClockIcon, ChartIcon, ActivityIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const NAV_ITEMS = [
 { href: "/analyze", label: "Analyze", icon: ScanIcon },
 { href: "/history", label: "History", icon: ClockIcon },
 { href: "/explain", label: "Explain", icon: ChartIcon },
 { href: "/about", label: "About", icon: ActivityIcon },
];

export function MobileNav() {
 const pathname = usePathname();

 return (
 <nav
 className={cn(
 "fixed inset-x-0 bottom-0 z-50 lg:hidden",
 "h-16 border-t border-slate-800/80",
 "bg-slate-950/90 backdrop-blur-xl"
 )}
 aria-label="Mobile"
 >
 <div className="flex items-center justify-around h-full px-2">
 {NAV_ITEMS.map((item) => {
 const Icon = item.icon;
 const active =
 pathname === item.href ||
 (item.href !== "/analyze" && pathname.startsWith(item.href));
 return (
 <a
 key={item.href}
 href={item.href}
 className={cn(
 "flex flex-col items-center gap-1 px-3 py-1.5 rounded-lg transition-colors relative",
 active ? "text-cyan-400" : "text-slate-500 hover:text-slate-300"
 )}
 >
 {active && (
 <span className="absolute -top-1 w-1 h-1 rounded-full bg-cyan-400" />
 )}
 <Icon size={22} />
 <span className="text-[10px] font-medium">{item.label}</span>
 </a>
 );
 })}
 </div>
 </nav>
 );
}
