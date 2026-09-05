"use client";

import { motion } from "framer-motion";

export function MitigationSteps({ steps }: { steps: string[] }) {
 return (
 <motion.div
 initial={{ opacity: 0, y: 12 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ duration: 0.4, delay: 0.15 }}
 className="rounded-xl border border-slate-800 bg-slate-900/50 p-6 backdrop-blur-sm"
 >
 <h3 className="text-sm font-semibold text-slate-300 uppercase tracking-wider mb-5">
 Mitigation Steps
 </h3>
 <div className="space-y-3">
 {steps.map((step, idx) => (
 <motion.div
 key={idx}
 initial={{ opacity: 0, x: -8 }}
 animate={{ opacity: 1, x: 0 }}
 transition={{ delay: idx * 0.08 }}
 className="flex items-start gap-3 p-3 rounded-lg hover:bg-slate-800/40 transition-colors group"
 >
 <span className="flex-shrink-0 w-6 h-6 rounded-full bg-cyan-500/10 border border-cyan-500/20 flex items-center justify-center">
 <svg className="w-3 h-3 text-cyan-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={3}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
 </svg>
 </span>
 <span className="text-sm text-slate-300 leading-relaxed pt-0.5">{step}</span>
 </motion.div>
 ))}
 </div>
 </motion.div>
 );
}
