import { ShieldIcon, ActivityIcon, ScanIcon, LockIcon } from "@/lib/icons";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";

const DEMO_DATA = {
 description:
 "NetSentinel AI is an AI-powered intrusion detection system that analyzes network traffic to identify potential cyber attacks. Using advanced machine learning models trained on the CIC-IDS2017 dataset, it classifies network flows into attack categories and maps them to the MITRE ATT&CK framework, providing actionable mitigation steps for security teams.",
 phases: [
 {
 name: "Data Ingestion",
 icon: "upload",
 description:
 "Network traffic is captured and parsed from PCAP files, CSV exports, or live log streams into structured flow features.",
 },
 {
 name: "Feature Extraction",
 icon: "scan",
 description:
 "Statistical and behavioral features are extracted including flow durations, byte counts, protocol flags, and connection patterns.",
 },
 {
 name: "Classification",
 icon: "activity",
 description:
 "A trained ensemble model evaluates each flow against known attack signatures and behavioral patterns to predict attack type and confidence.",
 },
 {
 name: "Explainability",
 icon: "shield",
 description:
 "LIME and SHAP post-hoc explainability methods identify which features most influenced each prediction, generating human-readable explanations.",
 },
 {
 name: "Reporting",
 icon: "lock",
 description:
 "Results are formatted into actionable reports with kill-chain positioning, mitigation steps, and visual explanations for SOC analysts.",
 },
 ],
 mitre_attack: [
 { technique_id: "T1046", name: "Network Service Scanning", phase: "Reconnaissance" },
 { technique_id: "T1190", name: "Exploit Public-Facing Application", phase: "Initial Access" },
 { technique_id: "T1059", name: "Command-Line Interface", phase: "Execution" },
 { technique_id: "T1055", name: "Process Injection", phase: "Privilege Escalation" },
 { technique_id: "T1071", name: "Application Layer Protocol", phase: "Command and Control" },
 { technique_id: "T1041", name: "Exfiltration Over C2 Channel", phase: "Exfiltration" },
 { technique_id: "T1078", name: "Valid Accounts", phase: "Defense Evasion" },
 { technique_id: "T1082", name: "System Information Discovery", phase: "Discovery" },
 ],
 team: [
 { name: "NetSentinel Team", role: "Full Stack & ML Engineering" },
 { name: "SIH 2025 Participants", role: "Problem Statement 153" },
 ],
 metrics: [
 { label: "Accuracy", value: "97.2%" },
 { label: "Precision", value: "96.8%" },
 { label: "Recall", value: "95.4%" },
 { label: "F1 Score", value: "96.1%" },
 { label: "False Positive Rate", value: "2.3%" },
 { label: "Supported Attacks", value: "15+" },
 { label: "Avg Latency", value: "< 500ms" },
 { label: "Dataset", value: "CIC-IDS2017" },
 ],
 techStack: [
 "Next.js 14",
 "TypeScript",
 "Python",
 "FastAPI",
 "scikit-learn",
 "XGBoost",
 "LIME",
 "SHAP",
 "Tailwind CSS",
 "TanStack Query",
 "Docker",
 ],
};

const phaseIcons: Record<string, React.ReactNode> = {
 upload: (
 <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
 </svg>
 ),
 scan: <ScanIcon className="h-6 w-6" />,
 activity: <ActivityIcon className="h-6 w-6" />,
 shield: <ShieldIcon className="h-5 w-5" />,
 lock: <LockIcon className="h-6 w-6" />,
};

export default function AboutPage() {
 const data = DEMO_DATA;

 return (
 <AppShell>
 <div className="max-w-6xl mx-auto space-y-8">
 {/* Hero */}
 <div className="text-center py-8">
 <div className="inline-flex items-center justify-center mb-4">
 <ShieldIcon className="h-14 w-14 text-cyan-400" />
 </div>
 <h1 className="text-4xl font-bold text-gradient tracking-tight">
 About NetSentinel AI
 </h1>
 <p className="text-sm text-slate-400 mt-3 max-w-xl mx-auto leading-relaxed">
 {data.description}
 </p>
 </div>

 {/* How It Works */}
 <Card title="How It Works" subtitle="5-Phase Attack Forecasting Pipeline">
 <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
 {data.phases.map((phase, idx) => (
 <div
 key={phase.name}
 className="relative rounded-lg border border-slate-700 bg-slate-800/40 p-5 text-center hover:border-cyan-500/30 hover:bg-slate-800/60 transition-colors group"
 >
 <div className="absolute top-3 right-3 text-xs font-mono text-slate-600">
 {String(idx + 1).padStart(2, "0")}
 </div>
 <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-cyan-500/10 text-cyan-400 mb-3 group-hover:bg-cyan-500/20 transition-colors">
 {phaseIcons[phase.icon]}
 </div>
 <h4 className="text-sm font-semibold text-slate-100 mb-1.5">
 {phase.name}
 </h4>
 <p className="text-xs text-slate-400 leading-relaxed">
 {phase.description}
 </p>
 </div>
 ))}
 </div>
 </Card>

 {/* MITRE ATT&CK */}
 <Card title="MITRE ATT&CK Coverage" subtitle="Detected attack techniques">
 <div className="overflow-x-auto">
 <table className="w-full text-sm">
 <thead>
 <tr className="border-b border-slate-700/60">
 <th className="text-left py-2.5 px-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Technique ID
 </th>
 <th className="text-left py-2.5 px-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Name
 </th>
 <th className="text-left py-2.5 px-3 text-xs font-semibold text-slate-400 uppercase tracking-wider">
 Phase
 </th>
 </tr>
 </thead>
 <tbody>
 {data.mitre_attack.map((t) => (
 <tr
 key={t.technique_id}
 className="border-b border-slate-800/50 hover:bg-slate-800/30 transition-colors"
 >
 <td className="py-2.5 px-3 font-mono text-xs text-cyan-400">{t.technique_id}</td>
 <td className="py-2.5 px-3 text-slate-200">{t.name}</td>
 <td className="py-2.5 px-3">
 <Badge variant="cyber">{t.phase}</Badge>
 </td>
 </tr>
 ))}
 </tbody>
 </table>
 </div>
 </Card>

 {/* Model Performance */}
 <Card title="Model Performance" subtitle="Evaluation metrics on test dataset">
 <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
 {data.metrics.map((metric) => (
 <div
 key={metric.label}
 className="text-center p-4 rounded-lg border border-slate-700 bg-slate-800/40 hover:border-cyan-500/20 transition-colors"
 >
 <p className="text-2xl font-bold text-gradient">{metric.value}</p>
 <p className="text-xs text-slate-400 mt-1 uppercase tracking-wider">{metric.label}</p>
 </div>
 ))}
 </div>
 </Card>

 {/* Team */}
 <Card title="Team Credits" subtitle="Built for SIH 2025 - Problem Statement 153">
 <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
 {data.team.map((member) => (
 <div
 key={member.name}
 className="flex items-center justify-between rounded-lg border border-slate-700 bg-slate-800/40 px-4 py-3"
 >
 <div className="flex items-center gap-3">
 <div className="flex h-9 w-9 items-center justify-center rounded-full bg-cyan-500/10 text-cyan-400">
 <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M15.75 6a3.75 3.75 0 11-7.5 0 3.75 3.75 0 017.5 0zM4.501 20.25h15a1.5 1.5 0 001.5-1.5V18a5.25 5.25 0 00-10.5 0v.75a1.5 1.5 0 01-1.5 1.5H4.5z" />
 </svg>
 </div>
 <span className="text-sm font-medium text-slate-200">{member.name}</span>
 </div>
 <span className="text-xs text-slate-500">{member.role}</span>
 </div>
 ))}
 </div>
 </Card>

 {/* Tech Stack */}
 <Card title="Technology Stack" subtitle="Built with modern tools and frameworks">
 <div className="flex flex-wrap gap-2">
 {data.techStack.map((tech) => (
 <span
 key={tech}
 className="inline-flex items-center px-3 py-1.5 rounded-lg text-xs font-medium bg-slate-800 border border-slate-700 text-slate-300 hover:border-cyan-500/30 hover:text-cyan-400 transition-colors"
 >
 {tech}
 </span>
 ))}
 </div>
 </Card>
 </div>
 </AppShell>
 );
}
