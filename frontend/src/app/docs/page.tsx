"use client";

import { useSmoothScroll } from "@/lib/lenis";
import { motion, useInView } from "framer-motion";
import { useRef } from "react";
import { AppShell } from "@/components/layout/AppShell";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import ScrollReveal from "@/components/ui/ScrollReveal";
import {
 BookOpen,
 Copy,
 Terminal,
 Rocket,
 ChevronRight,
 Play,
 FileText,
 Settings,
 Ship,
 AlertTriangle,
 Code,
 Globe,
 Server,
 Wrench,
 HardDrive,
 Shield,
} from "lucide-react";

const quickSteps = [
 {
 num: "01",
 icon: Copy,
 title: "Clone Repository",
 description:
 "Clone the NetSentinel AI repository to your local machine and navigate into the project directory.",
 code: "git clone https://github.com/netsentinel/ai.git && cd ai",
 },
 {
 num: "02",
 icon: Settings,
 title: "Configure Environment",
 description:
 "Copy the example environment file and add your API keys and model configuration.",
 code: "cp .env.example .env",
 },
 {
 num: "03",
 icon: Rocket,
 title: "Launch",
 description:
 "Start all services with Docker Compose. The platform will be available at localhost:8000.",
 code: "docker compose up -d",
 },
];

const apiEndpoints = [
 {
 method: "POST",
 methodColor: "cyan" as const,
 path: "/api/v1/analyze",
 description: "Upload network data for AI-powered analysis",
 response: `{
 "session_id": "abc-123",
 "status": "processing",
 "timestamp": "2025-01-15T10:00:00Z"
}`,
 },
 {
 method: "GET",
 methodColor: "emerald" as const,
 path: "/api/v1/status/{session_id}",
 description: "Poll the analysis status for a given session",
 response: `{
 "session_id": "abc-123",
 "status": "completed",
 "progress": 100
}`,
 },
 {
 method: "GET",
 methodColor: "emerald" as const,
 path: "/api/v1/results/{session_id}",
 description: "Fetch complete analysis results with predictions",
 response: `{
 "session_id": "abc-123",
 "attack_type": "DDoS",
 "confidence": 0.94,
 "kill_chain_stage": "Actions on Objectives"
}`,
 },
 {
 method: "GET",
 methodColor: "emerald" as const,
 path: "/api/v1/history",
 description: "Retrieve analysis history across sessions",
 response: `{
 "total": 42,
 "sessions": [
 { "session_id": "...", "attack_type": "..." }
 ]
}`,
 },
 {
 method: "GET",
 methodColor: "emerald" as const,
 path: "/api/v1/explain/{session_id}",
 description: "Get LIME/SHAP explainability data for a session",
 response: `{
 "lime": { "features": [...], "weights": [...] },
 "shap": { "base_value": 0.5, "features": [...] }
}`,
 },
 {
 method: "GET",
 methodColor: "emerald" as const,
 path: "/api/v1/health",
 description: "System health check endpoint",
 response: `{
 "status": "healthy",
 "model_loaded": true,
 "uptime_seconds": 86400
}`,
 },
];

const envVars = [
 { name: "DATABASE_URL", description: "PostgreSQL connection string", required: true },
 { name: "MODEL_PATH", description: "Path to the trained model weights", required: true },
 { name: "REDIS_URL", description: "Redis URL for session caching", required: true },
 { name: "API_KEY", description: "API key for authentication", required: true },
 { name: "LOG_LEVEL", description: "Logging verbosity (DEBUG, INFO, WARNING)", required: false },
 { name: "MAX_UPLOAD_SIZE", description: "Max file size in MB (default: 100)", required: false },
 { name: "ENABLE_TLS", description: "Enable TLS 1.3 for API connections", required: false },
 { name: "GPU_ENABLED", description: "Enable GPU acceleration", required: false },
];

const troubleshootingItems = [
 {
 question: "Docker containers keep restarting",
 answer:
 "Check Docker logs with `docker compose logs -f`. Common causes are insufficient memory (allocate at least 8GB), missing environment variables, or port conflicts. Ensure ports 8000, 6379, and 5432 are available.",
 },
 {
 question: "Model fails to load on startup",
 answer:
 "Verify the MODEL_PATH environment variable points to a valid model file. Ensure the model file has read permissions. Check available RAM — the model requires at least 4GB of free memory during loading.",
 },
 {
 question: "Analysis returns empty results",
 answer:
 "Ensure your input file is in a supported format (PCAP, PCAPNG, CSV, or LOG). For CSV files, ensure column names match the expected feature schema. Use the API reference to verify your request format.",
 },
 {
 question: "High false positive rate",
 answer:
 "Adjust the detection threshold in the model configuration. Lower values increase sensitivity but may increase false positives. We recommend tuning between 0.3 and 0.7 based on your network's baseline traffic patterns.",
 },
 {
 question: "GPU acceleration not working",
 answer:
 "Install the CUDA toolkit and ensure your PyTorch installation supports CUDA. Set GPU_ENABLED=true in your environment. Verify with `nvidia-smi` that the GPU is detected by Docker.",
 },
 {
 question: "Slow inference on large PCAP files",
 answer:
 "Enable streaming mode by passing `stream=true` in the analysis request. For very large files, consider pre-filtering with tcpdump or splitting the capture into smaller chunks under 500MB each.",
 },
];

function CodeBlock({ children }: { children: string }) {
 return (
 <div className="relative group">
 <pre className="rounded-lg border border-slate-700/60 bg-slate-950/80 px-4 py-3 text-xs font-mono text-cyan-300/90 overflow-x-auto">
 {children}
 </pre>
 <button
 className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity p-1.5 rounded-md bg-slate-800/80 border border-slate-700/50 hover:border-cyan-500/30"
 onClick={() => navigator.clipboard.writeText(children)}
 >
 <Copy className="h-3 w-3 text-slate-400" />
 </button>
 </div>
 );
}

export default function DocsPage() {
 useSmoothScroll();
 const heroRef = useRef<HTMLDivElement>(null);
 const heroInView = useInView(heroRef, { once: true });

 return (
 <AppShell>
 <div className="max-w-5xl mx-auto space-y-16">
 {/* Hero */}
 <ScrollReveal>
 <div ref={heroRef} className="text-center pt-10 pb-6 relative">
 {/* Background glow */}
 <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[300px] bg-cyan-500/10 rounded-full blur-[120px] pointer-events-none" />

 <div className="relative">
 <div className="inline-flex items-center justify-center mb-6">
 <div className="p-3 rounded-2xl bg-cyan-500/10 border border-cyan-500/20">
 <BookOpen className="h-8 w-8 text-cyan-400" />
 </div>
 </div>
 <h1 className="text-5xl font-bold tracking-tight font-display mb-4">
 <span className="text-gradient">Documentation</span>
 </h1>
 <p className="text-lg text-slate-400 max-w-2xl mx-auto leading-relaxed">
 Comprehensive guides for deploying, configuring, and using NetSentinel AI.
 Everything you need to get from zero to production-ready threat forecasting.
 </p>
 <div className="flex flex-wrap items-center justify-center gap-4 mt-8">
 <Button variant="cyber" size="lg" className="gap-2">
 <Play className="h-4 w-4" />
 Quick Start Guide
 </Button>
 <Button variant="outline" size="lg" className="gap-2">
 <FileText className="h-4 w-4" />
 API Reference
 </Button>
 </div>
 </div>
 </div>
 </ScrollReveal>

 {/* Quick Start */}
 <section>
 <ScrollReveal>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Getting Started</Badge>
 <h2 className="text-3xl font-bold text-slate-100 font-display">
 Quick Start
 </h2>
 <p className="text-sm text-slate-400 mt-2 max-w-xl mx-auto">
 Get NetSentinel AI running in under 5 minutes with three simple steps.
 </p>
 </div>
 </ScrollReveal>

 <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
 {quickSteps.map((step, idx) => (
 <ScrollReveal key={step.num} delay={idx * 0.15}>
 <div className="relative h-full rounded-2xl border border-slate-700/50 bg-slate-900/60 backdrop-blur-sm p-6 hover:border-cyan-500/30 transition-all duration-300 group overflow-hidden">
 {/* Gradient top border */}
 <div className="absolute top-0 left-0 right-0 h-[2px] bg-gradient-to-r from-cyan-500/0 via-cyan-500/40 to-cyan-500/0 opacity-0 group-hover:opacity-100 transition-opacity duration-500" />

 <div className="flex items-center justify-between mb-5">
 <div className="flex items-center gap-3">
 <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
 <step.icon className="h-5 w-5" />
 </div>
 <span className="font-mono text-xs text-slate-500">{step.num}</span>
 </div>
 <ChevronRight className="h-4 w-4 text-slate-600 group-hover:text-cyan-400 group-hover:translate-x-1 transition-all duration-300" />
 </div>

 <h3 className="text-base font-semibold text-slate-100 mb-2">
 {step.title}
 </h3>
 <p className="text-sm text-slate-400 leading-relaxed mb-4">
 {step.description}
 </p>
 <CodeBlock>{step.code}</CodeBlock>
 </div>
 </ScrollReveal>
 ))}
 </div>
 </section>

 {/* API Reference */}
 <section>
 <ScrollReveal>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Integration</Badge>
 <h2 className="text-3xl font-bold text-slate-100 font-display">
 REST API Reference
 </h2>
 <p className="text-sm text-slate-400 mt-2 max-w-xl mx-auto">
 A comprehensive REST API for integrating NetSentinel AI into your existing security infrastructure.
 </p>
 </div>
 </ScrollReveal>

 <div className="space-y-3">
 {apiEndpoints.map((endpoint, idx) => (
 <ScrollReveal key={endpoint.path} delay={idx * 0.08}>
 <div className="rounded-xl border border-slate-700/50 bg-slate-900/60 backdrop-blur-sm p-5 hover:border-cyan-500/20 transition-all duration-300 group">
 <div className="flex flex-col sm:flex-row sm:items-center gap-3 sm:gap-4">
 <div className="flex items-center gap-3 flex-shrink-0">
 <Badge
 variant={endpoint.methodColor === "cyan" ? "cyber" : "success"}
 className="font-mono text-xs px-2.5 py-1"
 >
 {endpoint.method}
 </Badge>
 <code className="text-sm font-mono text-cyan-300/90 whitespace-nowrap">
 {endpoint.path}
 </code>
 </div>
 <p className="text-sm text-slate-400 flex-1">
 {endpoint.description}
 </p>
 </div>
 <div className="mt-3 hidden sm:block">
 <details className="group/details">
 <summary className="text-xs text-slate-500 cursor-pointer hover:text-slate-400 transition-colors flex items-center gap-1">
 <Code className="h-3 w-3" />
 Response format
 </summary>
 <div className="mt-2">
 <CodeBlock>{endpoint.response}</CodeBlock>
 </div>
 </details>
 </div>
 </div>
 </ScrollReveal>
 ))}
 </div>
 </section>

 {/* Configuration */}
 <section>
 <ScrollReveal>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Setup</Badge>
 <h2 className="text-3xl font-bold text-slate-100 font-display">
 Configuration
 </h2>
 <p className="text-sm text-slate-400 mt-2 max-w-xl mx-auto">
 Environment variables, model parameters, and detection thresholds.
 </p>
 </div>
 </ScrollReveal>

 <ScrollReveal>
 <Card title="Environment Variables" className="mb-8">
 <div className="overflow-x-auto">
 <table className="w-full text-sm">
 <thead>
 <tr className="border-b border-slate-700/60">
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Variable
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Description
 </th>
 <th className="text-left py-3 px-4 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Required
 </th>
 </tr>
 </thead>
 <tbody>
 {envVars.map((v) => (
 <tr
 key={v.name}
 className="border-b border-slate-800/50 hover:bg-slate-800/20 transition-colors"
 >
 <td className="py-3 px-4 font-mono text-xs text-cyan-400">
 {v.name}
 </td>
 <td className="py-3 px-4 text-slate-300">{v.description}</td>
 <td className="py-3 px-4">
 <Badge variant={v.required ? "danger" : "default"}>
 {v.required ? "Required" : "Optional"}
 </Badge>
 </td>
 </tr>
 ))}
 </tbody>
 </table>
 </div>
 </Card>
 </ScrollReveal>

 <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
 <ScrollReveal>
 <Card title="Model Configuration">
 <div className="space-y-4">
 <div>
 <h4 className="text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
 Architecture
 </h4>
 <p className="text-sm text-slate-400 leading-relaxed">
 World Model with LSTM encoder (128 hidden units), Transformer attention layer (4 heads), and a decoder for K-step state forecasting.
 </p>
 </div>
 <div>
 <h4 className="text-xs font-semibold text-slate-300 uppercase tracking-wider mb-2">
 Training Parameters
 </h4>
 <div className="space-y-1.5">
 {[
 { label: "Epochs", value: "100" },
 { label: "Batch Size", value: "64" },
 { label: "Learning Rate", value: "1e-4" },
 { label: "Optimizer", value: "AdamW" },
 { label: "Forecast Horizon", value: "K=5 steps" },
 ].map((p) => (
 <div key={p.label} className="flex justify-between py-1.5 border-b border-slate-800/50 last:border-0">
 <span className="text-sm text-slate-400">{p.label}</span>
 <span className="text-sm font-mono text-cyan-300/80">{p.value}</span>
 </div>
 ))}
 </div>
 </div>
 </div>
 </Card>
 </ScrollReveal>

 <ScrollReveal delay={0.15}>
 <Card title="Threshold Tuning Guide">
 <div className="space-y-4">
 <p className="text-sm text-slate-400 leading-relaxed">
 Adjust the detection threshold to balance sensitivity against false positives
 based on your network environment.
 </p>
 <div className="space-y-2.5">
 {[
 { range: "0.1 - 0.3", label: "High Sensitivity", color: "text-emerald-400", desc: "Fewer missed attacks, more alerts" },
 { range: "0.3 - 0.5", label: "Balanced (Recommended)", color: "text-cyan-400", desc: "Good trade-off for most networks" },
 { range: "0.5 - 0.7", label: "Low Sensitivity", color: "text-amber-400", desc: "Fewer alerts, review baseline first" },
 { range: "0.7 - 0.9", label: "Critical Only", color: "text-red-400", desc: "Highest confidence attacks only" },
 ].map((t) => (
 <div
 key={t.range}
 className="flex items-start gap-3 p-3 rounded-lg border border-slate-700/40 bg-slate-800/30"
 >
 <code className="text-xs font-mono text-slate-500 mt-0.5 flex-shrink-0">
 {t.range}
 </code>
 <div>
 <span className={`text-sm font-medium ${t.color}`}>{t.label}</span>
 <p className="text-xs text-slate-500 mt-0.5">{t.desc}</p>
 </div>
 </div>
 ))}
 </div>
 </div>
 </Card>
 </ScrollReveal>
 </div>
 </section>

 {/* Deployment */}
 <section>
 <ScrollReveal>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Infrastructure</Badge>
 <h2 className="text-3xl font-bold text-slate-100 font-display">
 Deployment
 </h2>
 <p className="text-sm text-slate-400 mt-2 max-w-xl mx-auto">
 Deploy NetSentinel AI using your preferred infrastructure platform.
 </p>
 </div>
 </ScrollReveal>

 <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
 {[
 {
 icon: Ship,
 title: "Docker Compose",
 description: "Fastest way to get started. Includes all dependencies.",
 steps: [
 "git clone the repository",
 "Configure .env file",
 "Run docker compose up -d",
 "Access at http://localhost:8000",
 ],
 },
 {
 icon: Globe,
 title: "Kubernetes",
 description: "Production-grade orchestration with Helm charts.",
 steps: [
 "Add the NetSentinel Helm repo",
 "Customize values.yaml",
 "helm install netsentinel ./chart",
 "Configure ingress and TLS",
 ],
 },
 {
 icon: Server,
 title: "Manual Setup",
 description: "Direct installation for maximum control.",
 steps: [
 "Install Python 3.11+",
 "pip install -r requirements.txt",
 "Initialize database migrations",
 "Run uvicorn server:app --host 0.0.0.0",
 ],
 },
 ].map((deploy, idx) => (
 <ScrollReveal key={deploy.title} delay={idx * 0.1}>
 <div className="h-full rounded-2xl border border-slate-700/50 bg-slate-900/60 backdrop-blur-sm p-6 hover:border-cyan-500/20 transition-all duration-300">
 <div className="flex items-center gap-3 mb-4">
 <div className="p-2 rounded-lg bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
 <deploy.icon className="h-5 w-5" />
 </div>
 <h3 className="text-base font-semibold text-slate-100">
 {deploy.title}
 </h3>
 </div>
 <p className="text-sm text-slate-400 mb-4">{deploy.description}</p>
 <ol className="space-y-2.5">
 {deploy.steps.map((step, sIdx) => (
 <li key={sIdx} className="flex items-start gap-2.5">
 <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-cyan-500/10 text-[10px] font-mono text-cyan-400 border border-cyan-500/20 mt-0.5">
 {sIdx + 1}
 </span>
 <span className="text-sm text-slate-400 leading-relaxed">{step}</span>
 </li>
 ))}
 </ol>
 </div>
 </ScrollReveal>
 ))}
 </div>
 </section>

 {/* Troubleshooting */}
 <section>
 <ScrollReveal>
 <div className="text-center mb-10">
 <Badge variant="cyber" className="mb-3">Support</Badge>
 <h2 className="text-3xl font-bold text-slate-100 font-display">
 Troubleshooting
 </h2>
 <p className="text-sm text-slate-400 mt-2 max-w-xl mx-auto">
 Common issues and their solutions. Can&apos;t find what you need? Reach out on GitHub Discussions.
 </p>
 </div>
 </ScrollReveal>

 <ScrollReveal>
 <Card>
 <div className="space-y-2">
 {troubleshootingItems.map((item, idx) => (
 <details
 key={idx}
 className="group rounded-xl border border-slate-700/40 hover:border-cyan-500/20 transition-colors"
 >
 <summary className="flex items-center justify-between px-5 py-4 cursor-pointer list-none">
 <div className="flex items-center gap-3">
 <AlertTriangle className="h-4 w-4 text-amber-400 flex-shrink-0" />
 <span className="text-sm font-medium text-slate-200">
 {item.question}
 </span>
 </div>
 <motion.div
 animate={{ rotate: undefined }}
 className="flex-shrink-0"
 >
 <ChevronRight className="h-4 w-4 text-slate-500 group-open:rotate-90 transition-transform duration-200" />
 </motion.div>
 </summary>
 <motion.div
 initial={{ height: 0, opacity: 0 }}
 animate={{ height: "auto", opacity: 1 }}
 transition={{ duration: 0.3 }}
 className="overflow-hidden"
 >
 <div className="px-5 pb-4 text-sm text-slate-400 leading-relaxed pl-12">
 {item.answer}
 </div>
 </motion.div>
 </details>
 ))}
 </div>
 </Card>
 </ScrollReveal>
 </section>

 {/* Footer spacer */}
 <div className="h-16" />
 </div>
 </AppShell>
 );
}
