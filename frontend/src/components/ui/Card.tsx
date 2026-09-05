"use client";

import { type ReactNode } from "react";
import { cn } from "@/lib/utils";

interface CardProps {
 children: ReactNode;
 className?: string;
 title?: string;
 subtitle?: string;
 padding?: string;
}

export function Card({ children, className, title, subtitle, padding }: CardProps) {
 return (
 <div
 className={cn(
 "rounded-lg border border-slate-700 bg-slate-900 transition-colors hover:border-slate-600",
 padding ?? "",
 className
 )}
 >
 {(title || subtitle) && (
 <div className="px-5 py-4 border-b border-slate-700/60 space-y-0.5">
 {title && <h3 className="text-base font-semibold leading-none tracking-tight text-slate-100">{title}</h3>}
 {subtitle && <p className="text-sm text-slate-400">{subtitle}</p>}
 </div>
 )}
 {children}
 </div>
 );
}

interface CardHeaderProps {
 children: ReactNode;
 className?: string;
}

export function CardHeader({ children, className }: CardHeaderProps) {
 return (
 <div
 className={cn(
 "flex flex-col space-y-1.5 px-5 py-4 border-b border-slate-700/60",
 className
 )}
 >
 {children}
 </div>
 );
}

interface CardTitleProps {
 children: ReactNode;
 className?: string;
}

export function CardTitle({ children, className }: CardTitleProps) {
 return (
 <h3
 className={cn(
 "text-base font-semibold leading-none tracking-tight text-slate-100",
 className
 )}
 >
 {children}
 </h3>
 );
}

interface CardDescriptionProps {
 children: ReactNode;
 className?: string;
}

export function CardDescription({ children, className }: CardDescriptionProps) {
 return (
 <p
 className={cn(
 "text-sm text-slate-400",
 className
 )}
 >
 {children}
 </p>
 );
}

interface CardContentProps {
 children: ReactNode;
 className?: string;
}

export function CardContent({ children, className }: CardContentProps) {
 return (
 <div className={cn("p-5 pt-4", className)}>
 {children}
 </div>
 );
}

interface CardFooterProps {
 children: ReactNode;
 className?: string;
}

export function CardFooter({ children, className }: CardFooterProps) {
 return (
 <div
 className={cn(
 "flex items-center px-5 py-4 border-t border-slate-700/60",
 className
 )}
 >
 {children}
 </div>
 );
}

export function SkeletonCard() {
 return (
 <div className="rounded-lg border border-slate-700 bg-slate-900 p-5 animate-pulse space-y-3">
 <div className="h-4 w-32 bg-slate-700/60 rounded" />
 <div className="h-3 w-full bg-slate-700/40 rounded" />
 <div className="h-3 w-3/4 bg-slate-700/40 rounded" />
 </div>
 );
}

// Cyber variant — wrapper that adds the cyan left-border accent
interface CyberCardProps {
 children: ReactNode;
 className?: string;
}

export function CyberCard({ children, className }: CyberCardProps) {
 return (
 <div
 className={cn(
 "rounded-lg border border-slate-700 bg-slate-900 border-l-2 border-l-cyan-400 transition-colors hover:border-slate-600",
 className
 )}
 >
 {children}
 </div>
 );
}
