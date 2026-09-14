"use client";

import { useState, useRef } from "react";
import { motion } from "framer-motion";

interface TiltCardProps {
 children: React.ReactNode;
 className?: string;
 tiltAmount?: number;
 glare?: boolean;
}

export default function TiltCard({
 children,
 className = "",
 tiltAmount = 8,
 glare = true,
}: TiltCardProps) {
 const [transform, setTransform] = useState("");
 const ref = useRef<HTMLDivElement>(null);

 const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
 if (!ref.current) return;
 const rect = ref.current.getBoundingClientRect();
 const x = e.clientX - rect.left;
 const y = e.clientY - rect.top;
 const centerX = rect.width / 2;
 const centerY = rect.height / 2;
 const rotateX = ((y - centerY) / centerY) * -tiltAmount;
 const rotateY = ((x - centerX) / centerX) * tiltAmount;
 setTransform(
 `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) scale3d(1.02, 1.02, 1.02)`,
 );
 };

 const handleMouseLeave = () => {
 setTransform("perspective(1000px) rotateX(0) rotateY(0) scale3d(1, 1, 1)");
 };

 return (
 <motion.div
 ref={ref}
 className={className}
 onMouseMove={handleMouseMove}
 onMouseLeave={handleMouseLeave}
 transition={{ type: "spring", stiffness: 300, damping: 20 }}
 style={{ transform, transformStyle: "preserve-3d" }}
 >
 {children}
 {glare && (
 <div
 className="absolute inset-0 rounded-inherit opacity-0 hover:opacity-100 transition-opacity duration-300 pointer-events-none"
 style={{
 background:
 "radial-gradient(circle at center, rgba(6,182,212,0.1) 0%, transparent 70%)",
 borderRadius: "inherit",
 }}
 />
 )}
 </motion.div>
 );
}
