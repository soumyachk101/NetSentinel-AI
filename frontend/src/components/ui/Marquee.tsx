"use client";

import { motion } from "framer-motion";

interface MarqueeProps {
 items: string[];
 speed?: number;
 className?: string;
}

export default function Marquee({ items, speed = 20, className = "" }: MarqueeProps) {
 const doubled = [...items, ...items];

 return (
 <div className={`overflow-hidden ${className}`}>
 <motion.div
 className="flex gap-3 whitespace-nowrap"
 animate={{ x: [0, -items.length * 120] }}
 transition={{
 x: {
 repeat: Infinity,
 repeatType: "loop",
 duration: speed,
 ease: "linear",
 },
 }}
 >
 {doubled.map((item, idx) => (
 <span
 key={idx}
 className="inline-flex items-center px-4 py-2 rounded-full text-sm font-medium bg-slate-800/60 border border-slate-700/50 text-slate-300 hover:border-cyan-500/30 hover:text-cyan-400 transition-colors"
 >
 {item}
 </span>
 ))}
 </motion.div>
 </div>
 );
}
