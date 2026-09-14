"use client";

import { useSmoothScroll } from "@/lib/lenis";
import { motion, AnimatePresence } from "framer-motion";
import { useState } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Card, CardContent } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import FAQAccordion from "@/components/ui/FAQAccordion";
import ScrollReveal from "@/components/ui/ScrollReveal";
import {
 HelpCircle,
 Mail,
 MessageSquare,
 BookOpen,
 ArrowRight,
 Sparkles,
} from "lucide-react";

type Category = "General" | "Technical" | "Deployment" | "Security";

const CATEGORIES: (Category | "All")[] = ["All", "General", "Technical", "Deployment", "Security"];

const FAQ_ITEMS = [
 // General
 {
 category: "General" as Category,
 question: "What is NetSentinel AI?",
 answer:
 "AI-powered platform that analyzes network traffic to forecast cyber attacks using world models, mapping attacker progression through the MITRE ATT&CK kill chain before breach execution.",
 },
 {
 category: "General" as Category,
 question: "What problem does it solve?",
 answer:
 "Traditional IDS detects attacks after they happen. NetSentinel predicts the attack vector and stage before the breach is completed, giving SOC analysts precious time to intervene.",
 },
 {
 category: "General" as Category,
 question: "Who is it designed for?",
 answer:
 "SOC analysts, network security engineers, incident response teams, and organizations that need proactive threat intelligence from their network telemetry.",
 },
 {
 category: "General" as Category,
 question: "Is it open source?",
 answer:
 "The core framework is open source. Enterprise features and managed deployments are available separately.",
 },
 // Technical
 {
 category: "Technical" as Category,
 question: "What AI models do you use?",
 answer:
 "We use a World Model architecture combining LSTM for temporal pattern learning and Transformer for attention-based feature extraction. The model learns network state dynamics and forecasts K-step future states.",
 },
 {
 category: "Technical" as Category,
 question: "What data formats are supported?",
 answer:
 "PCAP and PCAPNG files, CSV exports from network monitoring tools, structured LOG files, and live Zeek/Bro streams. The system extracts 46 network features normalized into 32D state vectors.",
 },
 {
 category: "Technical" as Category,
 question: "How accurate is the model?",
 answer:
 "96.4% accuracy on the CIC-IDS2017 dataset with 94.2% precision and 95.1% recall. The false positive rate is 2.1%.",
 },
 {
 category: "Technical" as Category,
 question: "What is the MITRE ATT&CK integration?",
 answer:
 "Predicted network states are automatically mapped to MITRE ATT&CK tactics and techniques, showing exactly which stage of the kill chain the attacker is in.",
 },
 // Deployment
 {
 category: "Deployment" as Category,
 question: "How do I deploy NetSentinel AI?",
 answer:
 "The fastest way is Docker Compose: clone the repo, copy the environment file, and run `docker compose up -d`. Kubernetes Helm charts are also provided for production deployments.",
 },
 {
 category: "Deployment" as Category,
 question: "What are the system requirements?",
 answer:
 "Minimum: 8GB RAM, 4 CPU cores, 50GB storage. Recommended: 16GB RAM, 8 CPU cores, 100GB SSD. GPU acceleration is optional but recommended for large-scale analysis.",
 },
 {
 category: "Deployment" as Category,
 question: "Is there a REST API?",
 answer:
 "Yes. FastAPI provides a comprehensive REST API with endpoints for analysis, status polling, results retrieval, history, and explainability. Full API documentation is available.",
 },
 {
 category: "Deployment" as Category,
 question: "Can I integrate it with my existing SIEM?",
 answer:
 "Yes. NetSentinel outputs structured JSON that can be forwarded to Splunk, ELK, QRadar, and other SIEM platforms via REST webhooks or syslog.",
 },
 // Security
 {
 category: "Security" as Category,
 question: "Is my network data secure?",
 answer:
 "All processing happens on-premise by default. Your network traffic data never leaves your infrastructure unless you explicitly configure cloud processing.",
 },
 {
 category: "Security" as Category,
 question: "Does it support encrypted connections?",
 answer:
 "Yes. All API communication uses TLS 1.3. Data at rest is encrypted using AES-256. Database connections use SSL/TLS.",
 },
 {
 category: "Security" as Category,
 question: "Can it run in an air-gapped environment?",
 answer:
 "Yes. NetSentinel supports fully offline deployment. All models and dependencies are bundled in the Docker image. No external API calls are made.",
 },
];

const CATEGORY_DESCRIPTIONS: Record<Category, string> = {
 General: "Core concepts, mission, and overview",
 Technical: "AI models, accuracy, and integrations",
 Deployment: "Installation, APIs, and SIEM integration",
 Security: "Encryption, data handling, and compliance",
};

export default function FAQPage() {
 useSmoothScroll();
 const [activeCategory, setActiveCategory] = useState<Category | "All">("All");

 const filteredItems =
 activeCategory === "All"
 ? FAQ_ITEMS
 : FAQ_ITEMS.filter((item) => item.category === activeCategory);

 return (
 <AppShell>
 <div className="max-w-4xl mx-auto space-y-12">
 {/* Hero */}
 <ScrollReveal>
 <div className="text-center pt-10 pb-6 relative">
 {/* Background glow orbs */}
 <div className="absolute top-1/2 left-1/4 -translate-y-1/2 w-[400px] h-[400px] bg-cyan-500/10 rounded-full blur-[120px] pointer-events-none" />
 <div className="absolute top-1/2 right-1/4 -translate-y-1/2 w-[400px] h-[400px] bg-blue-500/10 rounded-full blur-[120px] pointer-events-none" />

 <div className="relative">
 <div className="inline-flex items-center justify-center mb-6">
 <div className="relative">
 <div className="absolute inset-0 bg-cyan-400/30 blur-2xl rounded-full" />
 <div className="relative p-4 rounded-2xl bg-cyan-500/10 border border-cyan-500/30">
 <HelpCircle className="h-10 w-10 text-cyan-400" />
 </div>
 </div>
 </div>
 <h1 className="text-5xl font-bold tracking-tight font-display mb-4">
 <span className="text-gradient">Frequently Asked Questions</span>
 </h1>
 <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
 Everything you need to know about NetSentinel AI. Can&apos;t find what you&apos;re looking for?
 Our team is here to help.
 </p>
 </div>
 </div>
 </ScrollReveal>

 {/* Category Tabs */}
 <ScrollReveal>
 <div className="sticky top-4 z-20 backdrop-blur-md">
 <div className="relative p-1 rounded-2xl border border-slate-700/60 bg-slate-900/70 backdrop-blur-md">
 <div className="flex items-center justify-between gap-1 overflow-x-auto no-scrollbar relative">
 {CATEGORIES.map((cat) => {
 const isActive = activeCategory === cat;
 return (
 <button
 key={cat}
 onClick={() => setActiveCategory(cat)}
 className={`relative z-10 flex items-center gap-2 px-5 py-2.5 rounded-xl text-sm font-medium whitespace-nowrap transition-colors duration-200 ${
 isActive ? "text-slate-100" : "text-slate-400 hover:text-slate-200"
 }`}
 >
 {isActive && (
 <motion.div
 layoutId="active-tab"
 className="absolute inset-0 rounded-xl bg-gradient-to-br from-cyan-500/20 to-blue-500/20 border border-cyan-500/30"
 transition={{ type: "spring", stiffness: 380, damping: 30 }}
 />
 )}
 <span className="relative z-10">{cat}</span>
 {isActive && cat !== "All" && (
 <Sparkles className="relative z-10 h-3 w-3 text-cyan-400" />
 )}
 </button>
 );
 })}
 </div>
 </div>
 </div>
 </ScrollReveal>

 {/* Active category description */}
 <AnimatePresence mode="wait">
 <motion.div
 key={activeCategory}
 initial={{ opacity: 0, y: 8 }}
 animate={{ opacity: 1, y: 0 }}
 exit={{ opacity: 0, y: -8 }}
 transition={{ duration: 0.25 }}
 >
 <div className="text-center -mt-4 mb-2">
 <p className="text-xs text-slate-500">
 {activeCategory === "All"
 ? `Showing all ${FAQ_ITEMS.length} questions`
 : `${CATEGORY_DESCRIPTIONS[activeCategory as Category]} — ${filteredItems.length} questions`}
 </p>
 </div>
 </motion.div>
 </AnimatePresence>

 {/* FAQ Accordion */}
 <section>
 <AnimatePresence mode="wait">
 <motion.div
 key={activeCategory}
 initial={{ opacity: 0, y: 16 }}
 animate={{ opacity: 1, y: 0 }}
 exit={{ opacity: 0, y: -8 }}
 transition={{ duration: 0.35, ease: [0.16, 1, 0.3, 1] }}
 >
 <FAQAccordion items={filteredItems} />
 </motion.div>
 </AnimatePresence>
 </section>

 {/* Contact CTA */}
 <ScrollReveal>
 <div className="relative">
 {/* Glow background */}
 <div className="absolute inset-0 bg-gradient-to-r from-cyan-500/5 via-blue-500/5 to-purple-500/5 rounded-3xl blur-xl" />

 <Card className="relative overflow-hidden">
 {/* Decorative pattern */}
 <div className="absolute top-0 right-0 w-64 h-64 opacity-5 pointer-events-none">
 <svg width="100%" height="100%" viewBox="0 0 100 100">
 <defs>
 <pattern id="grid" width="10" height="10" patternUnits="userSpaceOnUse">
 <path d="M 10 0 L 0 0 0 10" fill="none" stroke="currentColor" strokeWidth="0.5" />
 </pattern>
 </defs>
 <rect width="100%" height="100%" fill="url(#grid)" />
 </svg>
 </div>

 <div className="relative text-center py-8 px-4">
 <div className="inline-flex items-center justify-center mb-5">
 <div className="p-3 rounded-2xl bg-gradient-to-br from-cyan-500/10 to-blue-500/10 border border-cyan-500/20">
 <MessageSquare className="h-7 w-7 text-cyan-400" />
 </div>
 </div>
 <h2 className="text-3xl font-bold text-slate-100 font-display mb-3">
 Still have questions?
 </h2>
 <p className="text-base text-slate-400 max-w-lg mx-auto mb-7 leading-relaxed">
 Can&apos;t find the answer you&apos;re looking for? Our team is here to help with deployment,
 integration, and custom security use cases.
 </p>
 <div className="flex flex-wrap items-center justify-center gap-3">
 <Button variant="cyber" size="lg" className="gap-2">
 <Mail className="h-4 w-4" />
 Contact Support
 <ArrowRight className="h-4 w-4" />
 </Button>
 <Button variant="outline" size="lg" className="gap-2">
 <BookOpen className="h-4 w-4" />
 Read Documentation
 </Button>
 </div>
 <div className="flex items-center justify-center gap-3 mt-6">
 <Badge variant="cyber" className="text-xs">
 Average response: &lt; 24h
 </Badge>
 <Badge variant="success" className="text-xs">
 Support: 24/7
 </Badge>
 </div>
 </div>
 </Card>
 </div>
 </ScrollReveal>

 {/* Footer spacer */}
 <div className="h-8" />
 </div>
 </AppShell>
 );
}
