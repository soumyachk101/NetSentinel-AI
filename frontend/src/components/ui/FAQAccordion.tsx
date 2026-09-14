"use client";

import { motion, AnimatePresence } from "framer-motion";
import { ChevronDown } from "lucide-react";
import { useState } from "react";

interface FAQItem {
 question: string;
 answer: string;
 category?: string;
}

interface FAQAccordionProps {
 items: FAQItem[];
 className?: string;
}

export default function FAQAccordion({ items, className = "" }: FAQAccordionProps) {
 const [openIndex, setOpenIndex] = useState<number | null>(null);

 return (
 <div className={`space-y-3 ${className}`}>
 {items.map((item, idx) => (
 <div
 key={idx}
 className="rounded-xl border border-slate-700/60 bg-slate-900/60 overflow-hidden hover:border-cyan-500/20 transition-colors"
 >
 <button
 onClick={() => setOpenIndex(openIndex === idx ? null : idx)}
 className="w-full flex items-center justify-between px-5 py-4 text-left"
 >
 <span className="text-sm font-medium text-slate-200 pr-4">{item.question}</span>
 <motion.div
 animate={{ rotate: openIndex === idx ? 180 : 0 }}
 transition={{ duration: 0.2 }}
 className="flex-shrink-0"
 >
 <ChevronDown className="h-4 w-4 text-cyan-400" />
 </motion.div>
 </button>
 <AnimatePresence>
 {openIndex === idx && (
 <motion.div
 initial={{ height: 0, opacity: 0 }}
 animate={{ height: "auto", opacity: 1 }}
 exit={{ height: 0, opacity: 0 }}
 transition={{ duration: 0.3, ease: "easeInOut" }}
 >
 <div className="px-5 pb-4 text-sm text-slate-400 leading-relaxed">
 {item.answer}
 </div>
 </motion.div>
 )}
 </AnimatePresence>
 </div>
 ))}
 </div>
 );
}
