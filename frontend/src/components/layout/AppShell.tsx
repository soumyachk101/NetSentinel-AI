"use client";

import { type ReactNode } from "react";
import Sidebar from "./Sidebar";
import { Header } from "./Header";
import { MobileNav } from "./MobileNav";
import { cn } from "@/lib/utils";

export function AppShell({ children }: { children: ReactNode }) {
 return (
 <div className={cn("min-h-screen bg-grid-pattern")}>
 <Sidebar />
 <div className="lg:ml-[280px] pb-16 lg:pb-0">
 <Header />
 <main className="p-4 lg:p-8 max-w-7xl">
 {children}
 </main>
 </div>
 <MobileNav />
 </div>
 );
}
