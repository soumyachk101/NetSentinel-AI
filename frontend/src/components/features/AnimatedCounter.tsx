"use client";

import { useCountUp } from "react-countup";
import { useRef } from "react";

interface AnimatedCounterProps {
	end: number;
	prefix?: string;
	suffix?: string;
	duration?: number;
	decimals?: number;
	className?: string;
}

export default function AnimatedCounter({
	end,
	prefix = "",
	suffix = "",
	duration = 2,
	decimals = 0,
	className = "",
}: AnimatedCounterProps) {
	const ref = useRef<HTMLSpanElement>(null);

	const { start } = useCountUp({
		ref: ref as React.RefObject<HTMLElement>,
		end,
		start: 0,
		duration,
		decimals,
		prefix,
		suffix,
	});

	return <span ref={ref} className={className} />;
}
