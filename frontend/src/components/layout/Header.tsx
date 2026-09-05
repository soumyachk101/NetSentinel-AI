"use client";

import { usePathname } from "next/navigation";
import { ShieldIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";

const PAGE_TITLES: Record<string, string> = {
 analyze: "Attack Analysis",
 history: "Analysis History",
 explain: "Model Explainability",
 about: "About NetSentinel",
};

export function Header() {
 const pathname = usePathname();
 const pageName = PAGE_TITLES[pathname] ?? "NetSentinel";

 return (
 <header className="h-16 flex items-center justify-between px-6 lg:px-8 border-b border-slate-800/60 bg-slate-950/60 backdrop-blur-sm">
 <h1 className="text-base font-semibold text-slate-200 tracking-tight">{pageName}</h1>
 <div className="flex items-center gap-2">
 <div className="p-2 rounded-lg hover:bg-slate-800/60 text-slate-400 hover:text-slate-200 transition-colors cursor-pointer">
 <ShieldIcon size={18} />
 </div>
 </div>
 </header>
 );
}
