"use client";

import { type ReactNode } from "react";
import { cn } from "@/lib/utils";

interface CardProps {
	children: ReactNode;
	className?: string;
	title?: string;
	subtitle?: string;
	padding?: string;
	badge?: string;
}

export function Card({ children, className, title, subtitle, padding, badge }: CardProps) {
	return (
		<div
			className={cn(
				"relative rounded-none border border-white/10 bg-[#070b13]/90 backdrop-blur-md transition-all duration-200 hover:border-white/20",
				padding ?? "",
				className
			)}
		>
			{(title || subtitle) && (
				<div className="px-5 py-4 border-b border-white/[0.08] flex items-center justify-between">
					<div className="space-y-0.5">
						{title && (
							<h3 className="text-sm font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif] uppercase">
								{title}
							</h3>
						)}
						{subtitle && <p className="text-xs font-mono text-zinc-400">{subtitle}</p>}
					</div>
					{badge && (
						<span className="font-mono text-[10px] px-2 py-0.5 bg-white/[0.06] border border-white/10 text-zinc-300 uppercase tracking-wider">
							{badge}
						</span>
					)}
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
				"flex flex-col space-y-1 px-5 py-4 border-b border-white/[0.08]",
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
				"text-sm font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif] uppercase",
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
		<p className={cn("text-xs font-mono text-zinc-400", className)}>
			{children}
		</p>
	);
}

interface CardContentProps {
	children: ReactNode;
	className?: string;
}

export function CardContent({ children, className }: CardContentProps) {
	return <div className={cn("p-5", className)}>{children}</div>;
}

interface CardFooterProps {
	children: ReactNode;
	className?: string;
}

export function CardFooter({ children, className }: CardFooterProps) {
	return (
		<div
			className={cn(
				"flex items-center px-5 py-3 border-t border-white/[0.08] bg-black/40",
				className
			)}
		>
			{children}
		</div>
	);
}
