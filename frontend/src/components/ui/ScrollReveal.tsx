"use client";

import { motion, useInView } from "framer-motion";
import { useRef, ReactNode } from "react";

interface ScrollRevealProps {
 children: ReactNode;
 className?: string;
 delay?: number;
 direction?: "up" | "down" | "left" | "right" | "scale";
}

export default function ScrollReveal({
 children,
 className = "",
 delay = 0,
 direction = "up",
}: ScrollRevealProps) {
 const ref = useRef<HTMLDivElement>(null);
 const isInView = useInView(ref, { once: true, margin: "-50px" });

 const directions = {
 up: { hidden: { opacity: 0, y: 40 }, visible: { opacity: 1, y: 0 } },
 down: { hidden: { opacity: 0, y: -40 }, visible: { opacity: 1, y: 0 } },
 left: { hidden: { opacity: 0, x: -40 }, visible: { opacity: 1, x: 0 } },
 right: { hidden: { opacity: 0, x: 40 }, visible: { opacity: 1, x: 0 } },
 scale: { hidden: { opacity: 0, scale: 0.9 }, visible: { opacity: 1, scale: 1 } },
 };

 return (
 <motion.div
 ref={ref}
 className={className}
 initial={directions[direction].hidden}
 animate={isInView ? directions[direction].visible : directions[direction].hidden}
 transition={{ duration: 0.7, delay, ease: [0.16, 1, 0.3, 1] }}
 >
 {children}
 </motion.div>
 );
}
