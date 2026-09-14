"use client";

import { useEffect, useRef, useState } from "react";
import { useSmoothScroll } from "@/lib/lenis";
import { motion, useInView } from "framer-motion";
import CountUp from "react-countup";
import { Swiper, SwiperSlide } from "swiper/react";
import { Navigation, Autoplay } from "swiper/modules";
import type { Swiper as SwiperType } from "swiper";
import Link from "next/link";
import { LandingHeader } from "@/components/layout/LandingHeader";
import {
 Shield,
 Scan,
 Brain,
 Link2,
 Lightbulb,
 ShieldCheck,
 ArrowRight,
 ChevronDown,
 Globe,
 Cpu,
 Activity,
 Zap,
 GitBranch,
 FileSearch,
 CheckCircle2,
 Network,
 type LucideIcon,
} from "lucide-react";

import "swiper/css";
import "swiper/css/navigation";

/* ──────────────────────────────────────────────
 TYPE DEFINITIONS
 ────────────────────────────────────────────── */

interface FeatureCardProps {
 icon: LucideIcon;
 title: string;
 description: string;
 delay: number;
}

interface TimelineStep {
 num: string;
 title: string;
 description: string;
 icon: LucideIcon;
}

interface StatItem {
 value: string;
 label: string;
 suffix?: string;
 prefix?: string;
 end?: number;
 decimals?: number;
}

/* ──────────────────────────────────────────────
 CONSTANTS
 ────────────────────────────────────────────── */

const FEATURES: FeatureCardProps[] = [
 {
 icon: Network,
 title: "Network Traffic Ingestion",
 description:
 "Seamlessly ingest PCAP, CSV, and live Zeek streams. Extract 46 robust features per flow for comprehensive network visibility.",
 delay: 0,
 },
 {
 icon: Cpu,
 title: "Feature Extraction & Normalization",
 description:
 "Transform raw packets into 32-dimensional state vectors with rich temporal context, ready for deep learning models.",
 delay: 0.1,
 },
 {
 icon: Brain,
 title: "World Model Prediction",
 description:
 "LSTM + Transformer architecture learns network dynamics and forecasts attack patterns using learned world models.",
 delay: 0.2,
 },
 {
 icon: GitBranch,
 title: "Kill Chain Mapping",
 description:
 "Maps every prediction to MITRE ATT&CK framework stages, providing structured threat intelligence for SOC teams.",
 delay: 0.3,
 },
 {
 icon: Lightbulb,
 title: "Explainable AI",
 description:
 "LIME and SHAP post-hoc explanations reveal which features drive each prediction, building trust with security analysts.",
 delay: 0.4,
 },
 {
 icon: ShieldCheck,
 title: "Actionable Mitigation",
 description:
 "Generates SOC-ready reports with prioritized remediation steps, enabling rapid response to identified threats.",
 delay: 0.5,
 },
];

const TIMELINE: TimelineStep[] = [
 {
 num: "01",
 title: "Ingest",
 description:
 "Upload PCAP/CSV files or connect live Zeek streams. NetSentinel accepts all major network data formats.",
 icon: Scan,
 },
 {
 num: "02",
 title: "Extract",
 description:
 "46 features are computed per flow and normalized into 32D state vectors with temporal context windows.",
 icon: Cpu,
 },
 {
 num: "03",
 title: "Classify",
 description:
 "World Model + LSTM + Transformer ensemble classifies each flow into attack types with confidence scores.",
 icon: Brain,
 },
 {
 num: "04",
 title: "Explain",
 description:
 "LIME & SHAP generate human-readable explanations for every prediction, highlighting contributing features.",
 icon: Lightbulb,
 },
 {
 num: "05",
 title: "Report",
 description:
 "MITRE-mapped kill chain reports with severity levels and SOC-ready remediation steps are delivered.",
 icon: ShieldCheck,
 },
];

const STATS: StatItem[] = [
 { value: "96.4", label: "Accuracy", suffix: "%", end: 96.4, decimals: 1 },
 { value: "50K+", label: "Flows Analyzed", prefix: "", end: 50000 },
 { value: "7", label: "MITRE Stages", suffix: " Stages" },
 { value: "<200", label: "Latency", suffix: "ms", end: 200 },
];

const TECH_BADGES = [
 "Next.js",
 "TypeScript",
 "Python",
 "FastAPI",
 "LSTM",
 "Transformer",
 "SHAP",
 "LIME",
 "PostgreSQL",
 "Redis",
 "Celery",
 "Docker",
];

const TYPING_WORDS = ["World Models", "LSTM", "MITRE ATT&CK"];

/* ──────────────────────────────────────────────
 ANIMATION VARIANTS
 ────────────────────────────────────────────── */

const fadeInUp = {
 hidden: { opacity: 0, y: 30 },
 visible: (delay: number) => ({
 opacity: 1,
 y: 0,
 transition: { duration: 0.6, delay, ease: [0.25, 0.46, 0.45, 0.94] },
 }),
};

const staggerContainer = {
 hidden: {},
 visible: {
 transition: { staggerChildren: 0.08 },
 },
};

const timelineVariants = {
 hidden: { opacity: 0, x: -30 },
 visible: (i: number) => ({
 opacity: 1,
 x: 0,
 transition: { duration: 0.5, delay: i * 0.15, ease: "easeOut" },
 }),
};

/* ──────────────────────────────────────────────
 COMPONENTS
 ────────────────────────────────────────────── */

function AnimatedGradientText({ children, className = "" }: { children: React.ReactNode; className?: string }) {
 return (
 <span
 className={`bg-clip-text text-transparent bg-gradient-to-r from-accent-cyan to-blue-500 ${className}`}
 style={{
 backgroundImage: "linear-gradient(135deg, #06b6d4, #3b82f6)",
 WebkitBackgroundClip: "text",
 WebkitTextFillColor: "transparent",
 }}
 >
 {children}
 </span>
 );
}

function GlowOrb({ className = "", style }: { className?: string; style?: React.CSSProperties }) {
 return (
 <div
 className={`absolute rounded-full blur-[120px] opacity-20 pointer-events-none ${className}`}
 style={{
 background: "radial-gradient(circle, rgba(6,182,212,0.35) 0%, rgba(59,130,246,0.15) 50%, transparent 70%)",
 }}
 />
 );
}

function ScrollDownIndicator() {
 return (
 <motion.div
 className="absolute bottom-8 left-1/2 -translate-x-1/2 flex flex-col items-center gap-2"
 initial={{ opacity: 0 }}
 animate={{ opacity: 1 }}
 transition={{ delay: 2 }}
 >
 <span className="text-text-muted text-xs tracking-widest uppercase font-geist">Scroll</span>
 <motion.div
 animate={{ y: [0, 8, 0] }}
 transition={{ duration: 1.5, repeat: Infinity, ease: "easeInOut" }}
 >
 <ChevronDown className="w-5 h-5 text-accent-cyan" strokeWidth={1.5} />
 </motion.div>
 </motion.div>
 );
}

function TypingText() {
 const [displayed, setDisplayed] = useState("");
 const [wordIndex, setWordIndex] = useState(0);
 const [charIndex, setCharIndex] = useState(0);
 const [isDeleting, setIsDeleting] = useState(false);

 useEffect(() => {
 const currentWord = TYPING_WORDS[wordIndex] ?? "";

 if (!isDeleting) {
 if (charIndex <= currentWord.length) {
 const timeout = setTimeout(() => {
 setDisplayed(currentWord.slice(0, charIndex));
 setCharIndex(charIndex + 1);
 }, 80);
 return () => clearTimeout(timeout);
 } else {
 const timeout = setTimeout(() => setIsDeleting(true), 2000);
 return () => clearTimeout(timeout);
 }
 } else {
 if (charIndex >= 0) {
 const timeout = setTimeout(() => {
 setDisplayed(currentWord.slice(0, charIndex));
 setCharIndex(charIndex - 1);
 }, 40);
 return () => clearTimeout(timeout);
 } else {
 setIsDeleting(false);
 setWordIndex((prev) => (prev + 1) % TYPING_WORDS.length);
 }
 }
 }, [charIndex, isDeleting, wordIndex]);

  return (
    <div className="inline-flex items-center gap-2.5 px-4 py-2 rounded-full border border-accent-cyan/30 bg-accent-cyan/5 backdrop-blur-md shadow-[0_0_20px_rgba(6,182,212,0.12)]">
      <span className="relative flex h-2 w-2">
        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-accent-cyan opacity-75"></span>
        <span className="relative inline-flex rounded-full h-2 w-2 bg-accent-cyan"></span>
      </span>
      <span className="text-xs uppercase tracking-wider text-text-muted font-mono">Prediction Engine:</span>
      <span className="text-sm font-semibold font-mono text-accent-cyan min-w-[130px] text-left">
        {displayed}
        <span className="inline-block w-[2px] h-3.5 ml-0.5 bg-accent-cyan animate-pulse align-middle" />
      </span>
    </div>
  );
}

/* ─── HERO 3D COMPONENT ─── */

function Hero3D() {
 return (
 <div className="absolute inset-0 -z-10 opacity-40 flex items-center justify-center">
 <div className="w-64 h-64 border border-accent-cyan/20 rounded-full animate-pulse" />
 </div>
 );
}

/* ─── STATS COUNTER ─── */

function StatCard({ item, index }: { item: StatItem; index: number }) {
 const ref = useRef<HTMLDivElement>(null);
 const isInView = useInView(ref, { once: true, margin: "-50px" });

 return (
 <motion.div
 ref={ref}
 variants={fadeInUp}
 initial="hidden"
 animate={isInView ? "visible" : "hidden"}
 custom={index * 0.1}
 className="glass rounded-xl p-6 text-center border border-accent-cyan/20 hover:border-accent-cyan/40 transition-all duration-300 hover:shadow-glow-cyan"
 >
 {isInView && item.end != null ? (
 <CountUp
 start={0}
 end={item.end}
 decimals={item.decimals ?? 0}
 duration={2}
 suffix={item.suffix ?? ""}
 prefix={item.prefix ?? ""}
 separator={","}
 useEasing={true}
 className="block text-3xl md:text-4xl font-geist font-bold text-accent-cyan"
 />
 ) : (
 <span className="block text-3xl md:text-4xl font-geist font-bold text-accent-cyan">
 {item.value}
 </span>
 )}
 <span className="block text-text-secondary text-sm mt-2 tracking-wide">
 {item.label}
 </span>
 </motion.div>
 );
}

/* ─── FEATURE CARD ─── */

function FeatureCard({ icon: Icon, title, description, delay }: FeatureCardProps) {
 const ref = useRef<HTMLDivElement>(null);
 const isInView = useInView(ref, { once: true, margin: "-40px" });
 const [tilt, setTilt] = useState({ x: 0, y: 0 });

 const handleMouseMove = (e: React.MouseEvent<HTMLDivElement>) => {
 const rect = e.currentTarget.getBoundingClientRect();
 const x = ((e.clientX - rect.left) / rect.width - 0.5) * 8;
 const y = ((e.clientY - rect.top) / rect.height - 0.5) * 8;
 setTilt({ x: -y, y: x });
 };

 const handleMouseLeave = () => setTilt({ x: 0, y: 0 });

 return (
 <motion.div
 ref={ref}
 variants={fadeInUp}
 initial="hidden"
 animate={isInView ? "visible" : "hidden"}
 custom={delay}
 onMouseMove={handleMouseMove}
 onMouseLeave={handleMouseLeave}
 style={{ transform: `perspective(800px) rotateX(${tilt.x}deg) rotateY(${tilt.y}deg)` }}
 transition={{ transform: { type: "spring", stiffness: 200, damping: 15 } }}
 className="group relative rounded-xl p-6 border border-border-default bg-bg-card/80 backdrop-blur-sm hover:border-accent-cyan/40 transition-all duration-300 cursor-default"
 >
 <div className="absolute inset-0 rounded-xl bg-gradient-to-br from-accent-cyan/5 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-300" />

 <div className="relative z-10">
 <div className="w-12 h-12 rounded-lg bg-accent-cyan/10 border border-accent-cyan/20 flex items-center justify-center mb-4 group-hover:shadow-glow-cyan transition-shadow duration-300">
 <Icon className="w-6 h-6 text-accent-cyan" strokeWidth={1.5} />
 </div>
 <h3 className="text-lg font-grotesk font-semibold text-text-primary mb-2 group-hover:text-accent-cyan-light transition-colors">
 {title}
 </h3>
 <p className="text-text-secondary text-sm leading-relaxed">
 {description}
 </p>
 </div>
 </motion.div>
 );
}

/* ─── TIMELINE ITEM ─── */

function TimelineItem({ step, index }: { step: TimelineStep; index: number }) {
  const ref = useRef<HTMLDivElement>(null);
  const isInView = useInView(ref, { once: true, margin: "-60px" });
  const isLeft = index % 2 === 0;

  return (
    <motion.div
      ref={ref}
      variants={timelineVariants}
      initial="hidden"
      animate={isInView ? "visible" : "hidden"}
      custom={index}
      className="relative w-full mb-12 last:mb-0"
    >
      {/* Center dot — Desktop */}
      <div className="hidden md:flex absolute left-1/2 top-1/2 -translate-x-1/2 -translate-y-1/2 z-20 items-center justify-center">
        <div className="w-5 h-5 rounded-full bg-bg-primary border-2 border-accent-cyan flex items-center justify-center shadow-[0_0_12px_rgba(6,182,212,0.6)]">
          <div className="w-2 h-2 rounded-full bg-accent-cyan" />
        </div>
      </div>

      {/* Desktop alternating grid */}
      <div className="hidden md:grid md:grid-cols-2 gap-12 items-center w-full">
        {isLeft ? (
          <>
            <motion.div
              whileHover={{ scale: 1.02 }}
              className="glass rounded-xl p-6 border border-border-default hover:border-accent-cyan/40 transition-all duration-300 shadow-[0_4px_20px_rgba(0,0,0,0.3)] hover:shadow-glow-cyan"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="font-geist text-2xl font-bold text-accent-cyan/60">{step.num}</span>
                <div className="p-2 rounded-lg bg-accent-cyan/10 border border-accent-cyan/20">
                  <step.icon className="w-5 h-5 text-accent-cyan" strokeWidth={1.5} />
                </div>
              </div>
              <h3 className="text-lg font-grotesk font-semibold text-text-primary mb-2">{step.title}</h3>
              <p className="text-text-secondary text-sm leading-relaxed">{step.description}</p>
            </motion.div>
            <div />
          </>
        ) : (
          <>
            <div />
            <motion.div
              whileHover={{ scale: 1.02 }}
              className="glass rounded-xl p-6 border border-border-default hover:border-accent-cyan/40 transition-all duration-300 shadow-[0_4px_20px_rgba(0,0,0,0.3)] hover:shadow-glow-cyan"
            >
              <div className="flex items-center justify-between mb-3">
                <span className="font-geist text-2xl font-bold text-accent-cyan/60">{step.num}</span>
                <div className="p-2 rounded-lg bg-accent-cyan/10 border border-accent-cyan/20">
                  <step.icon className="w-5 h-5 text-accent-cyan" strokeWidth={1.5} />
                </div>
              </div>
              <h3 className="text-lg font-grotesk font-semibold text-text-primary mb-2">{step.title}</h3>
              <p className="text-text-secondary text-sm leading-relaxed">{step.description}</p>
            </motion.div>
          </>
        )}
      </div>

      {/* Mobile single column with vertical guide */}
      <div className="md:hidden flex items-start gap-4">
        <div className="flex flex-col items-center pt-2">
          <div className="w-3.5 h-3.5 rounded-full bg-accent-cyan shadow-[0_0_10px_rgba(6,182,212,0.8)] shrink-0" />
          {index < TIMELINE.length - 1 && (
            <div className="w-0.5 min-h-[80px] bg-gradient-to-b from-accent-cyan/60 to-accent-cyan/10 my-2" />
          )}
        </div>
        <motion.div
          whileHover={{ scale: 1.01 }}
          className="flex-1 glass rounded-xl p-5 border border-border-default hover:border-accent-cyan/40 transition-all duration-300"
        >
          <div className="flex items-center justify-between mb-2">
            <span className="font-geist text-xl font-bold text-accent-cyan/60">{step.num}</span>
            <div className="p-1.5 rounded-lg bg-accent-cyan/10 border border-accent-cyan/20">
              <step.icon className="w-4 h-4 text-accent-cyan" strokeWidth={1.5} />
            </div>
          </div>
          <h3 className="text-base font-grotesk font-semibold text-text-primary mb-1">{step.title}</h3>
          <p className="text-text-secondary text-xs sm:text-sm leading-relaxed">{step.description}</p>
        </motion.div>
      </div>
    </motion.div>
  );
}

/* ─── TECH MARQUEE ─── */

function TechMarquee() {
  const marqueeItems = [...TECH_BADGES, ...TECH_BADGES];

  return (
    <div className="relative overflow-hidden w-full max-w-full py-6">
      <div className="flex whitespace-nowrap overflow-hidden">
        <motion.div
          className="flex gap-4 shrink-0"
          animate={{ x: [0, -TECH_BADGES.length * 140] }}
          transition={{ repeat: Infinity, duration: 25, ease: "linear" }}
        >
          {marqueeItems.map((tech, i) => (
            <span
              key={i}
              className="inline-flex items-center px-4 py-2 rounded-full border border-border-default bg-bg-secondary/60 text-text-secondary text-sm font-geist hover:border-accent-cyan/30 hover:text-accent-cyan transition-colors duration-200"
            >
              {tech}
            </span>
          ))}
        </motion.div>
      </div>
      {/* Fade edges */}
      <div className="absolute left-0 top-0 bottom-0 w-24 bg-gradient-to-r from-bg-primary to-transparent pointer-events-none" />
      <div className="absolute right-0 top-0 bottom-0 w-24 bg-gradient-to-l from-bg-primary to-transparent pointer-events-none" />
    </div>
  );
}

/* ──────────────────────────────────────────────
 MAIN PAGE
 ────────────────────────────────────────────── */

export default function Home() {
 useSmoothScroll();

  return (
    <main className="relative min-h-screen bg-bg-primary text-text-primary overflow-x-hidden">
      <LandingHeader />

      {/* ════════════ HERO SECTION ════════════ */}
      <section className="relative min-h-screen flex items-center justify-center px-4 pt-28 pb-16">
 {/* Background elements */}
 <Hero3D />
 <GlowOrb className="top-1/4 -left-32 w-[500px] h-[500px]" />
 <GlowOrb className="bottom-1/4 -right-32 w-[400px] h-[400px]" />

 {/* Grid overlay */}
 <div
 className="absolute inset-0 -z-10 opacity-[0.03]"
 style={{
 backgroundImage: "linear-gradient(rgba(6,182,212,0.3) 1px, transparent 1px), linear-gradient(90deg, rgba(6,182,212,0.3) 1px, transparent 1px)",
 backgroundSize: "60px 60px",
 }}
 />

 {/* Content */}
 <motion.div
 className="relative z-10 text-center max-w-4xl mx-auto"
 initial={{ opacity: 0 }}
 animate={{ opacity: 1 }}
 transition={{ duration: 1 }}
 >
 {/* Badge */}
 <motion.div
 initial={{ opacity: 0, y: -20 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ delay: 0.2 }}
 className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full border border-accent-cyan/20 bg-accent-cyan/5 mb-8"
 >
 <Activity className="w-4 h-4 text-accent-cyan" />
 <span className="text-sm text-accent-cyan font-geist tracking-wide">
 AI-Powered Network Attack Forecasting
 </span>
 </motion.div>

          {/* Headline */}
          <motion.h1
            className="text-4xl sm:text-6xl md:text-7xl lg:text-8xl font-grotesk font-extrabold tracking-tight mb-6 leading-tight"
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.8 }}
          >
            <AnimatedGradientText>NetSentinel</AnimatedGradientText>{" "}
            <span className="text-text-primary">AI</span>
          </motion.h1>

 {/* Subheadline */}
 <motion.p
 className="text-lg sm:text-xl text-text-secondary max-w-2xl mx-auto mb-8 leading-relaxed"
 initial={{ opacity: 0, y: 20 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ delay: 0.5, duration: 0.6 }}
 >
 Predict threats before they breach your network.
 <br className="hidden sm:block" />
 <span className="text-text-muted">Advanced AI models for proactive cybersecurity defense.</span>
 </motion.p>

 {/* Typing effect */}
 <motion.div
 className="h-8 mb-10"
 initial={{ opacity: 0 }}
 animate={{ opacity: 1 }}
 transition={{ delay: 1 }}
 >
 <TypingText />
 </motion.div>

 {/* CTA Buttons */}
 <motion.div
 className="flex flex-col sm:flex-row items-center justify-center gap-4"
 initial={{ opacity: 0, y: 20 }}
 animate={{ opacity: 1, y: 0 }}
 transition={{ delay: 0.7 }}
 >
 <Link
 href="/analyze"
 className="group relative inline-flex items-center gap-2 px-8 py-4 rounded-xl bg-gradient-to-r from-accent-cyan to-blue-600 text-white font-semibold text-lg hover:shadow-glow-cyan transition-all duration-300 hover:scale-105"
 >
 <span>Launch Dashboard</span>
 <ArrowRight className="w-5 h-5 group-hover:translate-x-1 transition-transform" strokeWidth={2} />
 <div className="absolute inset-0 rounded-xl bg-gradient-to-r from-accent-cyan to-blue-600 opacity-0 group-hover:opacity-100 blur-xl transition-opacity duration-300 -z-10" />
 </Link>

 <Link
 href="/docs"
 className="inline-flex items-center gap-2 px-8 py-4 rounded-xl border border-border-strong text-text-primary font-semibold text-lg hover:border-accent-cyan/40 hover:text-accent-cyan transition-all duration-300 hover:bg-accent-cyan/5"
 >
 <span>View Documentation</span>
 <FileSearch className="w-5 h-5" strokeWidth={1.5} />
 </Link>
 </motion.div>
 </motion.div>

 <ScrollDownIndicator />
 </section>

 {/* ════════════ STATS BAR ════════════ */}
 <section className="relative py-16 px-4 border-y border-border-subtle">
 <div className="max-w-6xl mx-auto">
 <motion.div
 className="grid grid-cols-2 md:grid-cols-4 gap-4 md:gap-6"
 variants={staggerContainer}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-60px" }}
 >
 {STATS.map((stat, i) => (
 <StatCard key={stat.label} item={stat} index={i} />
 ))}
 </motion.div>
 </div>
 </section>

      {/* ════════════ FEATURES SECTION ════════════ */}
      <section id="features" className="relative py-24 px-4">
 <div className="max-w-6xl mx-auto">
 {/* Section header */}
 <motion.div
 className="text-center mb-16"
 initial={{ opacity: 0, y: 20 }}
 whileInView={{ opacity: 1, y: 0 }}
 viewport={{ once: true }}
 transition={{ duration: 0.6 }}
 >
 <h2 className="text-3xl sm:text-4xl md:text-5xl font-grotesk font-bold mb-4">
 How <AnimatedGradientText>NetSentinel AI</AnimatedGradientText> Works
 </h2>
 <p className="text-text-secondary max-w-xl mx-auto">
 A six-stage pipeline that transforms raw network traffic into actionable threat intelligence.
 </p>
 </motion.div>

 {/* Feature grid */}
 <motion.div
 className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
 variants={staggerContainer}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-40px" }}
 >
 {FEATURES.map((feature) => (
 <FeatureCard key={feature.title} {...feature} />
 ))}
 </motion.div>
 </div>
 </section>

      {/* ════════════ HOW IT WORKS TIMELINE ════════════ */}
      <section id="pipeline" className="relative py-24 px-4 border-t border-border-subtle">
 <div className="max-w-5xl mx-auto">
 {/* Section header */}
 <motion.div
 className="text-center mb-16"
 initial={{ opacity: 0, y: 20 }}
 whileInView={{ opacity: 1, y: 0 }}
 viewport={{ once: true }}
 transition={{ duration: 0.6 }}
 >
 <h2 className="text-3xl sm:text-4xl md:text-5xl font-grotesk font-bold mb-4">
 From <AnimatedGradientText>Traffic</AnimatedGradientText> to <AnimatedGradientText>Intelligence</AnimatedGradientText>
 </h2>
 <p className="text-text-secondary max-w-xl mx-auto">
 Five stages. Zero guesswork. Every prediction backed by explainable AI.
 </p>
 </motion.div>

 {/* Timeline */}
 <div className="relative">
 {/* Center line — desktop */}
 <div className="hidden md:block absolute left-1/2 top-0 bottom-0 w-px bg-gradient-to-b from-accent-cyan/30 via-accent-cyan/15 to-transparent -translate-x-1/2" />

 <motion.div
 variants={staggerContainer}
 initial="hidden"
 whileInView="visible"
 viewport={{ once: true, margin: "-40px" }}
 >
 {TIMELINE.map((step, i) => (
 <TimelineItem key={step.num} step={step} index={i} />
 ))}
 </motion.div>
 </div>
 </div>
 </section>

 {/* ════════════ TECH STACK MARQUEE ════════════ */}
 <section className="relative py-16 border-t border-border-subtle">
 <motion.div
 className="text-center mb-8"
 initial={{ opacity: 0 }}
 whileInView={{ opacity: 1 }}
 viewport={{ once: true }}
 >
 <p className="text-text-muted text-sm font-geist tracking-widest uppercase">
 Built with Modern Technology
 </p>
 </motion.div>
 <TechMarquee />
 </section>

 {/* ════════════ CTA SECTION ════════════ */}
 <section className="relative py-24 px-4">
 {/* Gradient bg */}
 <div className="absolute inset-0 -z-10">
 <div
 className="absolute inset-0 opacity-20"
 style={{
 background: "radial-gradient(ellipse at center, rgba(6,182,212,0.15) 0%, rgba(59,130,246,0.08) 40%, transparent 70%)",
 }}
 />
 </div>

 <motion.div
 className="max-w-3xl mx-auto text-center"
 initial={{ opacity: 0, y: 30 }}
 whileInView={{ opacity: 1, y: 0 }}
 viewport={{ once: true }}
 transition={{ duration: 0.7 }}
 >
 <h2 className="text-3xl sm:text-4xl md:text-5xl font-grotesk font-bold mb-4">
 Ready to <AnimatedGradientText>Forecast Attacks</AnimatedGradientText>?
 </h2>
 <p className="text-text-secondary text-lg mb-8 max-w-xl mx-auto">
 Launch the dashboard to analyze your network traffic with AI-powered precision.
 </p>
 <Link
 href="/analyze"
 className="group relative inline-flex items-center gap-3 px-10 py-5 rounded-xl bg-gradient-to-r from-accent-cyan to-blue-600 text-white font-semibold text-xl hover:shadow-glow-cyan transition-all duration-300 hover:scale-105"
 >
 <span>Get Started</span>
 <ArrowRight className="w-6 h-6 group-hover:translate-x-1 transition-transform" strokeWidth={2} />
 <div className="absolute inset-0 rounded-xl bg-gradient-to-r from-accent-cyan to-blue-600 opacity-0 group-hover:opacity-100 blur-2xl transition-opacity duration-300 -z-10" />
 </Link>

 <div className="flex items-center justify-center gap-6 mt-8 text-text-muted text-sm">
 <span className="flex items-center gap-1.5">
 <CheckCircle2 className="w-4 h-4 text-accent-green" />
 Free to use
 </span>
 <span className="flex items-center gap-1.5">
 <CheckCircle2 className="w-4 h-4 text-accent-green" />
 No signup required
 </span>
 <span className="flex items-center gap-1.5">
 <CheckCircle2 className="w-4 h-4 text-accent-green" />
 MITRE ATT&CK aligned
 </span>
 </div>
 </motion.div>
 </section>

 {/* ════════════ FOOTER ════════════ */}
 <footer className="border-t border-border-subtle py-8 px-4">
 <div className="max-w-6xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-4">
 <div className="flex items-center gap-2">
 <Shield className="w-5 h-5 text-accent-cyan" strokeWidth={1.5} />
 <span className="text-sm text-text-muted">
 NetSentinel AI {"©"} 2025 — Built for SIH 2025
 </span>
 </div>
 <nav className="flex items-center gap-6">
 <Link href="/about" className="text-sm text-text-muted hover:text-accent-cyan transition-colors">
 About
 </Link>
 <Link href="/docs" className="text-sm text-text-muted hover:text-accent-cyan transition-colors">
 Docs
 </Link>
 <Link href="/analyze" className="text-sm text-text-muted hover:text-accent-cyan transition-colors">
 Dashboard
 </Link>
 </nav>
 </div>
 </footer>

 </main>
 );
}
