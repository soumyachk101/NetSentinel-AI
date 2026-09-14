"use client";

import { type ReactNode } from "react";
import Sidebar from "./Sidebar";
import { Header } from "./Header";
import { MobileNav } from "./MobileNav";
import { cn } from "@/lib/utils";

export function AppShell({ children }: { children: ReactNode }) {
	return (
		<div className={cn("min-h-screen bg-[#05080f] text-slate-100 selection:bg-[#c81b1c] selection:text-white")}>
			<Sidebar />
			<div className="lg:ml-[280px] flex flex-col min-h-screen pb-16 lg:pb-0">
				<Header />
				<main className="flex-1 p-4 lg:p-8 max-w-[1600px] w-full mx-auto">
					{children}
				</main>
			</div>
			<MobileNav />
		</div>
	);
}
