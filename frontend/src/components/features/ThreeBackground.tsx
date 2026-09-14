"use client";

interface ThreeBackgroundProps {
	className?: string;
}

export default function ThreeBackground({ className = "" }: ThreeBackgroundProps) {
	return (
		<div
			className={`absolute inset-0 -z-10 pointer-events-none overflow-hidden ${className}`}
			aria-hidden="true"
		>
			<div className="absolute inset-0 bg-gradient-to-br from-cyan-500/5 via-transparent to-blue-500/5" />
			<div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] rounded-full bg-cyan-500/5 blur-3xl" />
		</div>
	);
}
