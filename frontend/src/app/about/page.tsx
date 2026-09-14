"use client";

import { useState, useEffect, useCallback } from "react";
import { motion, useInView, AnimatePresence } from "framer-motion";
import {
 Shield,
 Upload,
 Scan,
 Cpu,
 GitBranch,
 ArrowRight,
 Network,
 Zap,
 Lock,
 Brain,
 Code,
 Container,
 Server,
 Globe,
 Mail,
 ChevronRight,
} from "lucide-react";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { cn } from "@/lib/utils";

/* ──────────────────────────────────────────────
 Animation variants
 ────────────────────────────────────────────── */
const fadeUp = {
 hidden: { opacity: 0, y: 30 },
 visible: (i: number) => ({
 opacity: 1,
 y: 0,
 transition: { delay: i * 0.1, duration: 0.6, ease: [0.25, 0.46, 0.45, 0.94] as [number, number, number, number] },
 }),
};

const staggerContainer = {
 hidden: {},
 visible: { transition: { staggerChildren: 0.08, delayChildren: 0.1 } },
};

/* ──────────────────────────────────────────────
 Data
 ────────────────────────────────────────────── */
const STATS = [
 { label: "Model Accuracy", value: 96.4, suffix: "%", icon: Brain, color: "cyan" },
 { label: "MITRE Stages", value: 7, suffix: "", icon: GitBranch, color: "blue" },
 { label: "Inference Latency", value: 200, suffix: "ms", icon: Zap, color: "purple" },
 { label: "Features Extracted", value: 46, suffix: "", icon: Scan, color: "cyan" },
];

const PIPELINE_STEPS = [
 {
 step: "01",
 title: "Data Ingestion",
 description:
 "Network traffic is captured and parsed from PCAP files, CSV exports, or live Zeek streams into structured flow records ready for analysis.",
 icon: Upload,
 color: "from-cyan-500 to-blue-500",
 },
 {
 step: "02",
 title: "Feature Extraction",
 description:
 "46 network features are extracted from each flow, compressed into 32-dimensional state vectors that capture temporal and behavioral patterns.",
 icon: Scan,
 color: "from-blue-500 to-indigo-500",
 },
 {
 step: "03",
 title: "World Model",
 description:
 "An LSTM + Transformer architecture learns network dynamics and forecasts K-step future states, predicting attacker progression before it occurs.",
 icon: Brain,
 color: "from-indigo-500 to-purple-500",
 },
 {
 step: "04",
 title: "Kill Chain Mapping",
 description:
 "Predicted states are mapped to MITRE ATT&CK framework stages, identifying which phase of the attack lifecycle the threat represents.",
 icon: GitBranch,
 color: "from-purple-500 to-pink-500",
 },
 {
 step: "05",
 title: "Actionable Output",
 description:
 "Comprehensive mitigation steps, explainability reports via SHAP/LIME, and prioritized alerts are delivered to SOC analysts in real time.",
 icon: Shield,
 color: "from-pink-500 to-cyan-500",
 },
];

const MITRE_TECHNIQUES = [
 { id: "T1046", name: "Network Scanning", tactic: "Reconnaissance" },
 { id: "T1498", name: "Denial of Service", tactic: "Impact" },
 { id: "T1110", name: "Brute Force", tactic: "Credential Access" },
 { id: "T1071", name: "Application Layer Protocol", tactic: "Command & Control" },
 { id: "T1041", name: "Exfiltration Over C2 Channel", tactic: "Exfiltration" },
];

const TACTIC_COLORS: Record<string, string> = {
 Reconnaissance: "cyan",
 Impact: "red",
 "Credential Access": "amber",
 "Command & Control": "purple",
 Exfiltration: "blue",
};

const TECH_STACK = [
 { name: "Next.js 14", icon: Globe },
 { name: "TypeScript", icon: Code },
 { name: "Python", icon: Code },
 { name: "FastAPI", icon: Server },
 { name: "LSTM", icon: Brain },
 { name: "Transformer", icon: Cpu },
 { name: "SHAP", icon: Scan },
 { name: "LIME", icon: Zap },
 { name: "PostgreSQL", icon: Container },
 { name: "Redis", icon: Zap },
 { name: "Celery", icon: Network },
 { name: "Docker", icon: Container },
 { name: "Tailwind CSS", icon: Code },
];

/* ──────────────────────────────────────────────
 Animated Counter
 ────────────────────────────────────────────── */
function AnimatedCounter({
 value,
 suffix,
 duration = 2,
}: {
 value: number;
 suffix: string;
 duration?: number;
}) {
 const [display, setDisplay] = useState(0);
 const ref = useCallback((node: HTMLDivElement | null) => {
 if (!node) return;
 const observer = new IntersectionObserver(
 ([entry]) => {
 if (entry.isIntersecting) {
 let start = 0;
 const startTime = performance.now();
 function step(now: number) {
 const elapsed = (now - startTime) / 1000;
 const progress = Math.min(elapsed / duration, 1);
 const eased = 1 - Math.pow(1 - progress, 3);
 setDisplay(Math.round(eased * value));
 if (progress < 1) requestAnimationFrame(step);
 }
 requestAnimationFrame(step);
 observer.disconnect();
 }
 },
 { threshold: 0.5 }
 );
 observer.observe(node);
 return () => observer.disconnect();
 }, [value, duration]);

 return (
 <span ref={ref as any} className="tabular-nums">
 {display}
 {suffix}
 </span>
 );
}

/* ═══════════════════════════════════════════════
 ABOUT PAGE
 ═══════════════════════════════════════════════ */
export default function AboutPage() {
 const [headerTitle, setHeaderTitle] = useState("About NetSentinel");

 useEffect(() => {
 setHeaderTitle("About NetSentinel");
 }, []);

 return (
 <AppShell>
 <div className="max-w-6xl mx-auto space-y-10">
 {/* ── HERO ── */}
 <motion.div
 initial={{ opacity: 0, y: -20 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ duration: 0.7, ease: [0.25, 0.46, 0.45, 0.94] }}
 className="relative text-center pt-8 pb-6"
 >
 {/* Glow background */}
 <div className="absolute inset-0 flex items-center justify-center pointer-events-none">
 <div className="w-[400px] h-[400px] rounded-full bg-cyan-500/[0.04] blur-3xl" />
 </div>

 {/* Shield icon with glow */}
 <motion.div
 className="relative inline-flex items-center justify-center mb-6"
 animate={{ y: [0, -8, 0] }}
 transition={{ duration: 3, repeat: Infinity, ease: "easeInOut" }}
 >
 <div className="absolute inset-0 rounded-full bg-cyan-500/20 blur-2xl scale-150" />
 <div className="relative flex h-20 w-20 items-center justify-center rounded-2xl bg-gradient-to-br from-cyan-500/20 to-blue-500/10 border border-cyan-500/30">
 <Shield className="h-10 w-10 text-cyan-400" />
 </div>
 </motion.div>

 <h1 className="text-5xl md:text-6xl font-bold tracking-tight mb-4">
 <span className="bg-gradient-to-r from-cyan-400 via-blue-400 to-purple-400 bg-clip-text text-transparent">
 About NetSentinel AI
 </span>
 </h1>
 <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
 An AI-powered network attack forecasting platform that predicts cyber threats
 before they breach your infrastructure — using world models, LSTM, and
 Transformer architectures trained on real network traffic.
 </p>
 </motion.div>

 {/* ── MISSION ── */}
 <SectionWrapper>
 <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center">
 {/* Left: Mission text */}
 <div>
 <Badge variant="cyber" className="mb-4">Our Mission</Badge>
 <h2 className="text-3xl font-bold text-slate-100 mb-4">
 Preventing Cyber Attacks{" "}
 <span className="bg-gradient-to-r from-cyan-400 to-blue-400 bg-clip-text text-transparent">
 Before They Happen
 </span>
 </h2>
 <p className="text-slate-400 leading-relaxed mb-4">
 Traditional intrusion detection systems react to threats after they occur.
 NetSentinel AI shifts the paradigm by <span className="text-cyan-400 font-medium">forecasting</span> attacker
 progression through the kill chain, giving security teams precious time to
 intervene before a breach becomes a compromise.
 </p>
 <p className="text-slate-400 leading-relaxed">
 Built on cutting-edge deep learning research, our platform analyzes network
 flow patterns, learns temporal dynamics, and maps predicted attack stages to
 the MITRE ATT&CK framework — producing actionable intelligence at
 <span className="text-cyan-400 font-medium"> sub-200ms latency</span>.
 </p>
 </div>

 {/* Right: Stats grid */}
 <div className="grid grid-cols-2 gap-4">
 {STATS.map((stat, i) => {
 const Icon = stat.icon;
 return (
 <motion.div
 key={stat.label}
 custom={i}
 variants={fadeUp}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-50px" }}
 className="relative group"
 >
 <div className="relative rounded-xl border border-slate-700 bg-slate-900/80 p-5 overflow-hidden transition-all duration-300 hover:border-cyan-500/40 hover:shadow-[0_0_30px_rgba(6,182,212,0.1)]">
 {/* Subtle gradient bg */}
 <div className="absolute inset-0 bg-gradient-to-br from-cyan-500/[0.03] to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />

 <div className="relative">
 <div className="flex items-center gap-2 mb-3">
 <div className={cn(
 "flex h-8 w-8 items-center justify-center rounded-lg",
 stat.color === "cyan" && "bg-cyan-500/10 text-cyan-400",
 stat.color === "blue" && "bg-blue-500/10 text-blue-400",
 stat.color === "purple" && "bg-purple-500/10 text-purple-400",
 )}>
 <Icon className="h-4 w-4" />
 </div>
 <span className="text-xs text-slate-500 uppercase tracking-wider font-medium">
 {stat.label}
 </span>
 </div>
 <p className={cn(
 "text-3xl font-bold tabular-nums",
 stat.color === "cyan" && "text-cyan-400",
 stat.color === "blue" && "text-blue-400",
 stat.color === "purple" && "text-purple-400",
 )}>
 <AnimatedCounter value={stat.value} suffix={stat.suffix} />
 </p>
 </div>
 </div>
 </motion.div>
 );
 })}
 </div>
 </div>
 </SectionWrapper>

 {/* ── HOW IT WORKS ── */}
 <SectionWrapper>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Pipeline</Badge>
 <h2 className="text-3xl font-bold text-slate-100 mb-2">
 How It Works
 </h2>
 <p className="text-slate-400 max-w-xl mx-auto">
 A 5-stage pipeline that transforms raw network traffic into actionable threat intelligence.
 </p>
 </div>

 <div className="relative">
 {/* Vertical connecting line (desktop) */}
 <div className="hidden lg:block absolute left-1/2 top-0 bottom-0 w-px -translate-x-1/2">
 <div className="h-full w-full bg-gradient-to-b from-cyan-500/40 via-blue-500/40 to-purple-500/40" />
 </div>

 <div className="space-y-6 lg:space-y-0">
 {PIPELINE_STEPS.map((step, i) => {
 const Icon = step.icon;
 const isEven = i % 2 === 0;

 return (
 <motion.div
 key={step.step}
 custom={i}
 variants={fadeUp}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-60px" }}
 className="relative lg:grid lg:grid-cols-2 lg:gap-8 items-center"
 >
 {/* Left side (even = content, odd = spacer) */}
 <div className={cn(
 "lg:text-right",
 isEven ? "lg:pr-8" : "lg:order-2 lg:pl-8",
 !isEven && "lg:text-left",
 )}>
 {isEven && (
 <div className="hidden lg:block" /> // spacer handled by grid
 )}
 <PipelineCard step={step} Icon={Icon} index={i} />
 </div>

 {/* Center dot */}
 <div className="hidden lg:flex absolute left-1/2 -translate-x-1/2 items-center justify-center">
 <div className="relative">
 <div className="h-4 w-4 rounded-full bg-gradient-to-r from-cyan-500 to-blue-500 ring-4 ring-slate-900 z-10 relative" />
 <div className="absolute inset-0 h-4 w-4 rounded-full bg-cyan-400/40 animate-ping" />
 </div>
 </div>

 {/* Right side */}
 <div className={cn(
 !isEven ? "lg:pr-8 lg:text-right" : "lg:order-2 lg:pl-8",
 )}>
 {!isEven && (
 <div className="hidden lg:block" />
 )}
 {isEven ? (
 <div className="hidden lg:block lg:order-2" />
 ) : (
 <PipelineCard step={step} Icon={Icon} index={i} />
 )}
 </div>

 {/* Mobile: full width card */}
 <div className="lg:hidden">
 <PipelineCard step={step} Icon={Icon} index={i} />
 </div>
 </motion.div>
 );
 })}
 </div>
 </div>
 </SectionWrapper>

 {/* ── MITRE ATT&CK COVERAGE ── */}
 <SectionWrapper>
 <div className="text-center mb-8">
 <Badge variant="cyber" className="mb-3">MITRE ATT&CK</Badge>
 <h2 className="text-3xl font-bold text-slate-100 mb-2">
 Attack Technique Coverage
 </h2>
 <p className="text-slate-400 max-w-xl mx-auto">
 Our models detect and classify the following MITRE ATT&CK enterprise techniques.
 </p>
 </div>

 <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
 {MITRE_TECHNIQUES.map((tech, i) => (
 <motion.div
 key={tech.id}
 custom={i}
 variants={fadeUp}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-40px" }}
 whileHover={{ y: -4, transition: { duration: 0.2 } }}
 className="group relative rounded-xl border border-slate-700 bg-slate-900/80 p-5 transition-all duration-300 hover:border-cyan-500/40 hover:shadow-[0_0_30px_rgba(6,182,212,0.08)]"
 >
 <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-cyan-500/[0.02] to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />

 <div className="relative flex items-start justify-between">
 <div>
 <span className="font-mono text-sm text-cyan-400 font-semibold">
 {tech.id}
 </span>
 <p className="text-slate-200 font-medium mt-1">{tech.name}</p>
 </div>
 <Badge variant={TACTIC_COLORS[tech.tactic] as any}>
 {tech.tactic}
 </Badge>
 </div>

 <div className="mt-3 flex items-center gap-1 text-xs text-slate-500 group-hover:text-cyan-400/70 transition-colors">
 <Network className="h-3 w-3" />
 <span>Learn more on MITRE ATT&CK</span>
 <ChevronRight className="h-3 w-3" />
 </div>
 </motion.div>
 ))}
 </div>
 </SectionWrapper>

 {/* ── TECH STACK ── */}
 <SectionWrapper>
 <div className="text-center mb-8">
 <Badge variant="cyber" className="mb-3">Technology</Badge>
 <h2 className="text-3xl font-bold text-slate-100 mb-2">
 Built With Modern Tools
 </h2>
 <p className="text-slate-400 max-w-xl mx-auto">
 A full-stack architecture combining cutting-edge ML with robust infrastructure.
 </p>
 </div>

 <div className="flex flex-wrap justify-center gap-3">
 {TECH_STACK.map((tech, i) => {
 const Icon = tech.icon;
 return (
 <motion.div
 key={tech.name}
 custom={i}
 variants={fadeUp}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-30px" }}
 whileHover={{ scale: 1.05, y: -2 }}
 className="group flex items-center gap-2.5 rounded-lg border border-slate-700 bg-slate-900/80 px-4 py-2.5 transition-all duration-300 hover:border-cyan-500/40 hover:shadow-[0_0_20px_rgba(6,182,212,0.08)] cursor-default"
 >
 <Icon className="h-4 w-4 text-slate-500 group-hover:text-cyan-400 transition-colors" />
 <span className="text-sm text-slate-300 group-hover:text-slate-100 transition-colors font-medium">
 {tech.name}
 </span>
 </motion.div>
 );
 })}
 </div>
 </SectionWrapper>

 {/* ── TEAM ── */}
 <SectionWrapper>
 <div className="relative rounded-2xl border border-slate-700 bg-slate-900/80 overflow-hidden">
 {/* Decorative gradient */}
 <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-cyan-500 via-blue-500 to-purple-500" />
 <div className="absolute top-0 right-0 w-72 h-72 bg-cyan-500/[0.03] blur-3xl rounded-full -translate-y-1/2 translate-x-1/4" />

 <div className="relative px-8 py-10 text-center">
 <motion.div
 initial={{ scale: 0.8, opacity: 0 }}
 whileInView={{ scale: 1, opacity: 1 }}
 viewport={{ once: true }}
 transition={{ duration: 0.5 }}
 className="inline-flex items-center justify-center mb-5"
 >
 <div className="relative">
 <div className="absolute inset-0 rounded-full bg-cyan-500/20 blur-xl" />
 <div className="relative flex h-14 w-14 items-center justify-center rounded-full bg-slate-800 border border-cyan-500/30">
 <Shield className="h-7 w-7 text-cyan-400" />
 </div>
 </div>
 </motion.div>

 <h2 className="text-2xl font-bold text-slate-100 mb-2">
 NetSentinel Team
 </h2>
 <p className="text-slate-400 max-w-lg mx-auto mb-1">
 Built for the{" "}
 <span className="text-cyan-400 font-medium">Smart India Hackathon 2025</span>
 </p>
 <p className="text-sm text-slate-500">
 Problem Statement 153 — AI-Powered Network Attack Forecasting
 </p>

 <div className="mt-6 flex items-center justify-center gap-6 text-xs text-slate-500">
 <div className="flex items-center gap-1.5">
 <div className="h-1.5 w-1.5 rounded-full bg-emerald-400 shadow-[0_0_6px_rgba(34,197,94,0.5)]" />
 <span>System Operational</span>
 </div>
 <div className="w-px h-3 bg-slate-700" />
 <span>v2.4.1</span>
 </div>
 </div>
 </div>
 </SectionWrapper>
 </div>
 </AppShell>
 );
}

/* ──────────────────────────────────────────────
 Shared helpers
 ────────────────────────────────────────────── */

function SectionWrapper({ children }: { children: React.ReactNode }) {
 const ref = useCallback((node: HTMLDivElement | null) => {
 if (!node) return;
 }, []);
 return (
 <motion.section
 ref={ref}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-80px" }}
 variants={staggerContainer}
 >
 {children}
 </motion.section>
 );
}

function PipelineCard({
 step,
 Icon,
 index,
}: {
 step: typeof PIPELINE_STEPS[0];
 Icon: React.ElementType;
 index: number;
}) {
 const ref = useCallback((node: HTMLDivElement | null) => {
 if (!node) return;
 }, []);

 return (
 <motion.div
 ref={ref}
 custom={index}
 variants={fadeUp}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-50px" }}
 className="relative rounded-xl border border-slate-700 bg-slate-900/80 p-6 transition-all duration-300 hover:border-cyan-500/30 group"
 >
 {/* Gradient accent */}
 <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-cyan-500/[0.02] to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />
 <div className="absolute top-0 left-0 right-0 h-px bg-gradient-to-r from-transparent via-cyan-500/0 to-transparent group-hover:via-cyan-500/30 transition-all duration-500" />

 <div className="relative">
 <div className="flex items-center gap-3 mb-3">
 <div className={cn(
 "flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br text-white",
 step.color,
 )}>
 <Icon className="h-5 w-5" />
 </div>
 <span className="font-mono text-xs text-slate-600 font-medium">
 STEP {step.step}
 </span>
 </div>
 <h3 className="text-base font-semibold text-slate-100 mb-2 group-hover:text-cyan-400 transition-colors">
 {step.title}
 </h3>
 <p className="text-sm text-slate-400 leading-relaxed">
 {step.description}
 </p>
 </div>
 </motion.div>
 );
}
