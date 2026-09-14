"use client";

import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence, useInView } from "framer-motion";
import CountUp from "react-countup";
import {
	ShieldIcon,
	ScanIcon,
	AlertIcon as AlertTriangleIcon,
	ActivityIcon,
	TrendingUpIcon,
	UploadIcon,
	BellIcon,
	FileIcon,
	NetworkIcon as ServerIcon,
	ChartIcon as BarChart3Icon,
	ZapIcon,
	CheckIcon,
} from "@/lib/icons";
import { cn } from "@/lib/utils";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import FileUploadZone from "@/components/features/FileUploadZone";
import { AttackTypeCard } from "@/components/features/AttackTypeCard";
import { KillChainVisualizer } from "@/components/features/KillChainVisualizer";
import { FeatureContributions } from "@/components/features/FeatureContributions";
import { ProbabilityChart } from "@/components/features/ProbabilityChart";
import { MitigationSteps } from "@/components/features/MitigationSteps";
import { analyzeTraffic, getAnalysisResult } from "@/services/analysis";
import { runAnalysis, getStatus } from "@/lib/api";
import type { AnalysisResponse } from "@/types";
import { KILL_CHAIN_STAGES } from "@/constants/api";

type AnalysisState = "idle" | "uploading" | "processing" | "done" | "error";

const DEMO_RESULT: AnalysisResponse = {
	session_id: "demo-" + crypto.randomUUID(),
	timestamp: new Date().toISOString(),
	attack_type: "DDoS",
	confidence: 0.94,
	kill_chain_stage: "Actions on Objectives",
	probability_distribution: {
		DDoS: 0.94,
		DoS: 0.03,
		PortScan: 0.01,
		Benign: 0.01,
		WebAttack: 0.01,
	},
	feature_importance: [],
	mitigation_steps: [
		"Deploy DDoS mitigation at the network edge using traffic scrubbing and rate limiting.",
		"Enable SYN cookies and reduce SYN-ACK retry thresholds on affected servers.",
		"Block or rate-limit source IPs exhibiting abnormal packet-rate and byte-volume patterns.",
		"Coordinate with upstream ISP to implement BGP flow specification filtering.",
		"Review and harden perimeter firewall rules to drop suspicious volumetric traffic.",
	],
	timeline: [
		{ time: "14:32:01", event: "Elevated packet rate detected", severity: "medium" },
		{ time: "14:32:15", event: "Volumetric flood pattern confirmed", severity: "high" },
		{ time: "14:32:45", event: "DDoS classification finalized", severity: "critical" },
	],
	top_features: [
		{ feature: "flow_duration", contribution: 0.35, description: "Short-lived flows indicating flood traffic" },
		{ feature: "flow_packets_per_sec", contribution: 0.28, description: "Unusually high packet rate per flow" },
		{ feature: "flow_bytes_per_sec", contribution: 0.22, description: "Elevated byte throughput suggesting volumetric attack" },
		{ feature: "syn_ratio", contribution: 0.10, description: "High SYN flag ratio consistent with SYN flood" },
		{ feature: "avg_packet_size", contribution: 0.05, description: "Slightly reduced average packet size" },
	],
};

const RECENT_ANALYSES = [
	{
		id: "SES-2024-001",
		file: "capture_20240912.pcap",
		attackType: "DDoS",
		confidence: 94,
		status: "completed",
		timestamp: "2024-09-12 14:32:45",
		severity: "high",
	},
	{
		id: "SES-2024-002",
		file: "traffic_log_09.csv",
		attackType: "PortScan",
		confidence: 87,
		status: "completed",
		timestamp: "2024-09-12 10:15:22",
		severity: "high",
	},
	{
		id: "SES-2024-003",
		file: "web_traffic.log",
		attackType: "WebAttack",
		confidence: 71,
		status: "completed",
		timestamp: "2024-09-11 18:44:10",
		severity: "critical",
	},
	{
		id: "SES-2024-004",
		file: "internal_scan.pcapng",
		attackType: "BruteForce",
		confidence: 92,
		status: "completed",
		timestamp: "2024-09-11 03:22:55",
		severity: "critical",
	},
	{
		id: "SES-2024-005",
		file: "normal_traffic.csv",
		attackType: "Benign",
		confidence: 98,
		status: "completed",
		timestamp: "2024-09-10 21:08:33",
		severity: "low",
	},
];

/* ─── Stagger container ─── */
const container = {
	hidden: { opacity: 0 },
	show: {
		opacity: 1,
		transition: { staggerChildren: 0.06 },
	},
};
const item = {
	hidden: { opacity: 0, y: 12 },
	show: { opacity: 1, y: 0, transition: { duration: 0.4 } },
};

/* ─── Stats data ─── */
const STATS = [
	{
		label: "Total Scans",
		value: 12847,
		suffix: "",
		icon: ShieldIcon,
		color: "cyan",
		sub: "+12.5% from last month",
	},
	{
		label: "Threats Detected",
		value: 342,
		suffix: "",
		icon: AlertTriangleIcon,
		color: "amber",
		sub: "23 critical",
	},
	{
		label: "Avg Confidence",
		value: 91.2,
		suffix: "%",
		icon: ActivityIcon,
		color: "cyan",
		decimal: true,
	},
	{
		label: "Model Accuracy",
		value: 96.4,
		suffix: "%",
		icon: TrendingUpIcon,
		color: "emerald",
		decimal: true,
		trend: "+2.1%",
	},
];

/* ─── Severity badge styles ─── */
function severityBadgeClass(severity: string) {
	switch (severity) {
		case "critical":
			return "bg-red-500/10 text-red-400 border border-red-500/30 shadow-[0_0_12px_rgba(239,68,68,0.15)]";
		case "high":
			return "bg-amber-500/10 text-amber-400 border border-amber-500/30 shadow-[0_0_12px_rgba(245,158,11,0.15)]";
		case "medium":
			return "bg-cyan-500/10 text-cyan-400 border border-cyan-500/30";
		default:
			return "bg-emerald-500/10 text-emerald-400 border border-emerald-500/30";
	}
}

/* ─── StatCard ─── */
function StatCard({
	stat,
	delay,
}: {
	stat: typeof STATS[0];
	delay: number;
}) {
	const ref = useRef<HTMLDivElement>(null);
	const inView = useInView(ref, { once: true });

	return (
		<motion.div
			ref={ref}
			variants={item}
			transition={{ delay }}
			whileHover={{ y: -3 }}
			className={cn(
				"relative overflow-hidden rounded-xl border border-slate-800 bg-slate-900/80 backdrop-blur-sm p-5 group",
				"transition-all duration-300 hover:border-slate-600 hover:shadow-[0_8px_32px_rgba(0,0,0,0.35),0_0_24px_rgba(6,182,212,0.1)]"
			)}
		>
			{/* Top glow line */}
			<div className="absolute top-0 left-4 right-4 h-px bg-gradient-to-r from-transparent via-cyan-500/40 to-transparent opacity-0 group-hover:opacity-100 transition-opacity duration-500" />

			<div className="flex items-start justify-between mb-4">
				<div
					className={cn(
						"p-2.5 rounded-xl border",
						stat.color === "cyan"
							? "bg-cyan-500/10 border-cyan-500/20 text-cyan-400 shadow-[0_0_18px_rgba(6,182,212,0.2)]"
							: stat.color === "amber"
								? "bg-amber-500/10 border-amber-500/20 text-amber-400 shadow-[0_0_18px_rgba(245,158,11,0.2)]"
								: "bg-emerald-500/10 border-emerald-500/20 text-emerald-400 shadow-[0_0_18px_rgba(34,197,94,0.2)]"
					)}
				>
					<stat.icon className="w-5 h-5" />
				</div>
				{stat.trend && (
					<span className="text-[11px] font-medium text-emerald-400 flex items-center gap-1 bg-emerald-500/8 px-2 py-1 rounded-full">
						<TrendingUpIcon className="w-3 h-3" />
						{stat.trend}
					</span>
				)}
			</div>

			<div className="space-y-1">
				<p className="text-2xl font-bold text-slate-100 tracking-tight font-mono">
					{inView ? (
						<CountUp
							start={0}
							end={stat.value}
							duration={2}
						/>
					) : (
						<span className="text-slate-700">--</span>
					)}
				</p>
				<p className="text-xs text-slate-400 font-medium uppercase tracking-wider">
					{stat.label}
				</p>
			</div>

			<p className="text-[11px] text-slate-500 mt-2">{stat.sub}</p>
		</motion.div>
	);
}

/* ─── Main Page ─── */
export default function AnalyzePage() {
	const [file, setFile] = useState<File | null>(null);
	const [analysisState, setAnalysisState] = useState<AnalysisState>("idle");
	const [result, setResult] = useState<AnalysisResponse | null>(null);
	const [error, setError] = useState<string | null>(null);
	const [progress, setProgress] = useState(0);
	const [sessionId, setSessionId] = useState<string | null>(null);
	const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
	const progressIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

	// Current time display
	const [now, setNow] = useState(new Date());
	useEffect(() => {
		const t = setInterval(() => setNow(new Date()), 30000);
		return () => clearInterval(t);
	}, []);

	// Cleanup polling on unmount
	useEffect(() => {
		return () => {
			if (pollRef.current) clearInterval(pollRef.current);
			if (progressIntervalRef.current) clearInterval(progressIntervalRef.current);
		};
	}, []);

	function handleFileSelect(selectedFile: File | null) {
		setFile(selectedFile);
		if (selectedFile) {
			setAnalysisState("idle");
			setError(null);
			setResult(null);
			setProgress(0);
			setSessionId(null);
		}
	}

	function resetToIdle() {
		if (pollRef.current) clearInterval(pollRef.current);
		if (progressIntervalRef.current) clearInterval(progressIntervalRef.current);
		setFile(null);
		setAnalysisState("idle");
		setResult(null);
		setError(null);
		setProgress(0);
		setSessionId(null);
	}

	// Uploading state
	useEffect(() => {
		if (analysisState !== "uploading" || !file) return;

		let startTime: number | null = null;
		const duration = 2000;
		const targetProgress = 90;
		let animationId: number;

		function animate(timestamp: number) {
			if (!startTime) startTime = timestamp;
			const elapsed = timestamp - startTime;
			const fraction = Math.min(elapsed / duration, 1);
			const eased = 1 - Math.pow(1 - fraction, 3);
			const current = Math.round(eased * targetProgress);
			setProgress(current);

			if (fraction < 1) {
				animationId = requestAnimationFrame(animate);
			} else {
				setProgress(90);
				setAnalysisState("processing");
				triggerUpload();
			}
		}

		animationId = requestAnimationFrame(animate);
		return () => {
			if (animationId) cancelAnimationFrame(animationId);
		};
		// eslint-disable-next-line react-hooks/exhaustive-deps
	}, [analysisState, file]);

	async function triggerUpload() {
		if (!file) return;
		try {
			const formData = new FormData();
			formData.append("file", file);
			const response = await runAnalysis(formData);
			setSessionId(response.session_id);
		} catch (err) {
			setError(err instanceof Error ? err.message : "Upload failed. Please try again.");
			setAnalysisState("error");
		}
	}

	// Processing state
	useEffect(() => {
		if (analysisState !== "processing" || !sessionId) return;

		let attempts = 0;
		const maxAttempts = 60;

		progressIntervalRef.current = setInterval(() => {
			setProgress((prev) => {
				if (prev < 99) return Math.min(prev + 1, 99);
				return prev;
			});
		}, 1000);

		pollRef.current = setInterval(async () => {
			attempts++;
			try {
				const statusData = await getStatus(sessionId);
				if (statusData.status === "done" || statusData.status === "completed") {
					clearAllIntervals();
					setProgress(100);
					try {
						const fullResult = await getAnalysisResult(sessionId);
						setResult(fullResult as AnalysisResponse);
						setAnalysisState("done");
					} catch {
						setError("Failed to retrieve analysis results.");
						setAnalysisState("error");
					}
				} else if (statusData.status === "failed") {
					clearAllIntervals();
					setError("Analysis failed on the server.");
					setAnalysisState("error");
				}
			} catch {
				// transient error — continue polling
			}

			if (attempts >= maxAttempts) {
				clearAllIntervals();
				setError("Analysis timed out. The server did not respond in time.");
				setAnalysisState("error");
			}
		}, 1500);

		function clearAllIntervals() {
			if (pollRef.current) { clearInterval(pollRef.current); pollRef.current = null; }
			if (progressIntervalRef.current) { clearInterval(progressIntervalRef.current); progressIntervalRef.current = null; }
		}

		return () => clearAllIntervals();
		// eslint-disable-next-line react-hooks/exhaustive-deps
	}, [analysisState, sessionId]);

	function handleLoadDemo() {
		if (pollRef.current) clearInterval(pollRef.current);
		if (progressIntervalRef.current) clearInterval(progressIntervalRef.current);

		setFile(null);
		setError(null);
		setResult(null);
		setSessionId(DEMO_RESULT.session_id);
		setAnalysisState("processing");
		setProgress(0);

		let prog = 0;
		const timer = setInterval(() => {
			prog += Math.floor(Math.random() * 10) + 3;
			if (prog >= 100) {
				prog = 100;
				clearInterval(timer);
				setTimeout(() => {
					setResult(DEMO_RESULT);
					setAnalysisState("done");
					setProgress(100);
				}, 300);
			}
			setProgress(prog);
		}, 300);
	}

	const isBusy = analysisState === "uploading" || analysisState === "processing";

	const probabilityData = result
		? Object.entries(result.probability_distribution).map(([label, probability]) => ({
				label,
				probability,
			}))
		: [];

	const killChainIndex = result
		? KILL_CHAIN_STAGES.findIndex(
				(s) => s.toLowerCase() === result.kill_chain_stage.toLowerCase()
			)
		: 0;

	const dateStr = now.toLocaleDateString("en-US", {
		weekday: "short",
		month: "short",
		day: "numeric",
	});
	const timeStr = now.toLocaleTimeString("en-US", {
		hour: "2-digit",
		minute: "2-digit",
	});

	return (
		<AppShell>
			<motion.div
				className="space-y-8"
				variants={container}
				initial="hidden"
				animate="show"
			>
				{/* ─── Dashboard Header ─── */}
				<motion.div variants={item} className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
					<div>
						<div className="flex items-center gap-3 mb-2">
							<div className="h-px w-8 bg-gradient-to-r from-cyan-400 to-transparent" />
							<span className="text-[11px] font-semibold uppercase tracking-[0.2em] text-cyan-400">
								Command Center
							</span>
						</div>
						<h1 className="text-3xl lg:text-4xl font-bold tracking-tight">
							<span className="text-gradient">Attack Forecasting</span>
						</h1>
						<p className="text-sm text-slate-400 mt-2 max-w-2xl leading-relaxed">
							Upload network traffic to identify threats and map attacker
							progression through the MITRE ATT&CK kill chain.
						</p>
					</div>

					<div className="flex items-center gap-4 shrink-0">
						<div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-slate-800/50 border border-slate-700/60">
							<ServerIcon className="w-4 h-4 text-cyan-400" />
							<span className="text-xs text-slate-300 font-medium">{dateStr}</span>
							<span className="text-xs text-slate-500">|</span>
							<span className="text-xs text-slate-400 font-mono">{timeStr}</span>
						</div>
						<button
							type="button"
							className="relative p-2.5 rounded-lg bg-slate-800/50 border border-slate-700/60 hover:border-cyan-500/30 text-slate-400 hover:text-cyan-400 transition-all duration-200 hover:shadow-[0_0_16px_rgba(6,182,212,0.15)]"
							aria-label="Notifications"
						>
							<BellIcon className="w-4 h-4" />
							<span className="absolute top-2 right-2 w-1.5 h-1.5 rounded-full bg-cyan-400 shadow-[0_0_6px_rgba(6,182,212,0.7)]" />
						</button>
					</div>
				</motion.div>

				{/* ─── Stats Overview Row ─── */}
				<motion.div variants={container} className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
					{STATS.map((stat, idx) => (
						<StatCard key={stat.label} stat={stat} delay={0.08 * idx} />
					))}
				</motion.div>

				{/* ─── Main Analysis Panel ─── */}
				<motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-6">
					{/* LEFT: Upload Zone (1/3) */}
					<div className="lg:col-span-1 space-y-4">
						<div
							className="rounded-xl border border-slate-800 bg-slate-900/80 backdrop-blur-sm overflow-hidden"
						>
							{/* Card header with accent */}
							<div className="px-5 py-4 border-b border-slate-800/80 flex items-center gap-3">
								<div className="p-1.5 rounded-md bg-cyan-500/10 border border-cyan-500/20">
									<UploadIcon className="w-4 h-4 text-cyan-400" />
								</div>
								<div>
									<h3 className="text-sm font-semibold text-slate-100">New Analysis</h3>
									<p className="text-xs text-slate-500">Upload network capture</p>
								</div>
							</div>

							<div className="p-5 space-y-4">
								<FileUploadZone
									onFileSelect={handleFileSelect}
									currentFile={file}
									disabled={isBusy}
								/>

								{/* Supported formats */}
								<div className="flex flex-wrap gap-2">
									{["PCAP", "CSV", "LOG"].map((fmt) => (
										<span
											key={fmt}
											className="inline-flex items-center gap-1.5 text-[11px] font-medium text-slate-400 bg-slate-800/60 border border-slate-700/60 px-2.5 py-1 rounded-md"
										>
											<CheckIcon className="w-3 h-3 text-cyan-500/70" />
											{fmt}
										</span>
									))}
								</div>

								{/* Action buttons */}
								<div className="flex flex-col gap-2">
									<Button
										onClick={() => {}}
										disabled={!file || isBusy}
										loading={isBusy}
										variant="cyber"
										size="lg"
										className="w-full"
									>
										<ZapIcon className="w-4 h-4 mr-2" />
										{isBusy ? "Processing..." : "Run Analysis"}
									</Button>
									<Button
										onClick={handleLoadDemo}
										disabled={isBusy}
										variant="outline"
										className="w-full"
									>
										<BarChart3Icon className="w-4 h-4 mr-2" />
										Load Demo
									</Button>
								</div>
							</div>
						</div>

						{/* Progress card */}
						<AnimatePresence mode="wait">
							{(analysisState === "uploading" || analysisState === "processing") && (
								<motion.div
									key="progress"
									initial={{ opacity: 0, y: 8 }}
									animate={{ opacity: 1, y: 0 }}
									exit={{ opacity: 0, y: -8 }}
									className="rounded-xl border border-cyan-500/20 bg-slate-900/80 backdrop-blur-sm p-5"
								>
									<div className="flex items-center justify-between text-sm mb-3">
										<span className="text-slate-300 flex items-center gap-2">
											{analysisState === "uploading" ? (
												<>
													<UploadIcon className="h-4 w-4 text-cyan-400" />
													Uploading file...
												</>
											) : (
												<>
													<ActivityIcon className="h-4 w-4 text-cyan-400 animate-pulse" />
													Analyzing traffic patterns...
												</>
											)}
										</span>
										<span className="text-cyan-400 font-mono font-bold text-sm">
											{progress}%
										</span>
									</div>

									{/* Animated progress bar */}
									<div className="relative w-full h-2 bg-slate-800 rounded-full overflow-hidden">
										<motion.div
											className="absolute inset-y-0 left-0 rounded-full bg-gradient-to-r from-cyan-500 via-blue-500 to-cyan-400"
											style={{ width: `${progress}%` }}
											transition={{ duration: 0.3 }}
										/>
										{/* Shimmer sweep */}
										<div
											className="absolute inset-y-0 rounded-full pointer-events-none"
											style={{
												width: `${progress}%`,
												background: "linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.15) 50%, transparent 100%)",
												backgroundSize: "200% 100%",
												animation: "shimmer 1.8s ease-in-out infinite",
											}}
										/>
									</div>

									<div className="mt-3 flex items-center gap-2">
										<div className="flex-1 h-px bg-gradient-to-r from-cyan-500/30 via-cyan-500/10 to-transparent" />
										<p className="text-[11px] text-slate-500">
											{analysisState === "uploading"
												? "Uploading and parsing network capture..."
												: "Extracting features, classifying traffic..."}
										</p>
									</div>
								</motion.div>
							)}
						</AnimatePresence>

						{/* Error state card */}
						<AnimatePresence mode="wait">
							{analysisState === "error" && error && (
								<motion.div
									key="error"
									initial={{ opacity: 0, y: 8 }}
									animate={{ opacity: 1, y: 0 }}
									exit={{ opacity: 0, y: -8 }}
									className="rounded-xl border border-red-500/30 bg-red-500/5 p-5"
								>
									<div className="flex items-start gap-3">
										<div className="flex-shrink-0 mt-0.5 p-1.5 rounded-lg bg-red-500/10">
											<AlertTriangleIcon className="h-5 w-5 text-red-400" />
										</div>
										<div className="flex-1 min-w-0">
											<p className="text-red-400 font-medium text-sm">Analysis Failed</p>
											<p className="text-xs text-slate-400 mt-1">{error}</p>
										</div>
										<Button
											onClick={resetToIdle}
											variant="outline"
											size="sm"
											className="shrink-0"
										>
											Retry
										</Button>
									</div>
								</motion.div>
							)}
						</AnimatePresence>
					</div>

					{/* RIGHT: Results area (2/3) */}
					<div className="lg:col-span-2">
						<AnimatePresence mode="wait">
							{/* Idle state */}
							{analysisState === "idle" && !error && (
								<motion.div
									key="idle"
									initial={{ opacity: 0, y: 8 }}
									animate={{ opacity: 1, y: 0 }}
									exit={{ opacity: 0, y: -8 }}
									transition={{ duration: 0.3 }}
								>
									<div className="rounded-xl border border-slate-800 bg-slate-900/60 backdrop-blur-sm p-10 relative overflow-hidden">
										{/* Background glow */}
										<div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-64 h-64 bg-cyan-500/[0.07] rounded-full blur-3xl pointer-events-none" />

										<div className="relative flex flex-col items-center justify-center text-center">
											<div className="relative mb-6">
												<div className="absolute inset-0 blur-2xl bg-cyan-500/20 rounded-full" />
												<div className="relative w-20 h-20 rounded-2xl bg-gradient-to-br from-cyan-500/15 to-blue-500/15 border border-cyan-500/20 flex items-center justify-center shadow-[0_0_40px_rgba(6,182,212,0.2)]">
													<ShieldIcon className="h-10 w-10 text-cyan-400" />
												</div>
											</div>
											<p className="text-lg font-semibold text-slate-200 mb-1">
												Ready to analyze
											</p>
											<p className="text-sm text-slate-500 max-w-md leading-relaxed">
												Upload a network capture file or load demo data to begin
												attack forecasting with our AI model.
											</p>

											<div className="flex items-center gap-6 mt-8 text-[11px] text-slate-500">
												<span className="flex items-center gap-1.5">
													<span className="w-1 h-1 rounded-full bg-cyan-500" />
													PCAP / PCAPNG
												</span>
												<span className="flex items-center gap-1.5">
													<span className="w-1 h-1 rounded-full bg-cyan-500" />
													CSV
												</span>
												<span className="flex items-center gap-1.5">
													<span className="w-1 h-1 rounded-full bg-cyan-500" />
													LOG
												</span>
												<span className="flex items-center gap-1.5">
													<span className="w-1 h-1 rounded-full bg-slate-600" />
													Max 500MB
												</span>
											</div>
										</div>
									</div>
								</motion.div>
							)}

							{/* Processing skeletons */}
							{analysisState === "processing" && (
								<motion.div
									key="processing"
									initial={{ opacity: 0 }}
									animate={{ opacity: 1 }}
									className="grid grid-cols-1 md:grid-cols-2 gap-4"
								>
									{[
										{ w: "w-32", lh: 3 },
										{ w: "w-40", lh: 3 },
										{ w: "w-36", lh: 2 },
										{ w: "w-28", lh: 2 },
									].map((s, i) => (
										<motion.div
											key={i}
											initial={{ opacity: 0 }}
											animate={{ opacity: 1 }}
											transition={{ delay: i * 0.1 }}
											className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3"
										>
											<div className="h-4 w-32 rounded skeleton" />
											<div className="h-3 w-full rounded skeleton" />
											<div className={`h-3 ${s.w} rounded skeleton`} />
										</motion.div>
									))}
								</motion.div>
							)}

							{/* Done state — results */}
							{analysisState === "done" && result && (
								<motion.div
									key="done"
									initial={{ opacity: 0, y: 12 }}
									animate={{ opacity: 1, y: 0 }}
									transition={{ duration: 0.4, ease: "easeOut" }}
									className="grid grid-cols-1 gap-4"
								>
									{/* Top row: AttackTypeCard (1/3) + KillChain (2/3) */}
									<div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
										<div className="lg:col-span-1">
											<AttackTypeCard
												attackType={result.attack_type}
												confidence={result.confidence}
												killChainStage={result.kill_chain_stage}
											/>
										</div>
										<div className="lg:col-span-2">
											<KillChainVisualizer
												currentStage={killChainIndex >= 0 ? killChainIndex : 0}
												stages={[...KILL_CHAIN_STAGES]}
											/>
										</div>
									</div>

									{/* Middle row: Probability + FeatureContributions */}
									<div className="grid grid-cols-1 md:grid-cols-2 gap-4">
										<ProbabilityChart
											data={probabilityData}
										/>
										{result.top_features && result.top_features.length > 0 && (
											<FeatureContributions features={result.top_features} />
										)}
									</div>

									{/* Bottom row: Mitigation steps */}
									{result.mitigation_steps && result.mitigation_steps.length > 0 && (
										<MitigationSteps steps={result.mitigation_steps} />
									)}
								</motion.div>
							)}
						</AnimatePresence>
					</div>
				</motion.div>

				{/* ─── Recent Analyses Table ─── */}
				<motion.div variants={item} className="space-y-4">
					<div className="flex items-center gap-3">
						<div className="h-px flex-1 bg-gradient-to-r from-transparent via-slate-700/60 to-transparent" />
						<h2 className="text-xs font-semibold uppercase tracking-[0.18em] text-slate-500">
							Recent Analyses
						</h2>
						<div className="h-px flex-1 bg-gradient-to-r from-transparent via-slate-700/60 to-transparent" />
					</div>

					<div className="rounded-xl border border-slate-800 bg-slate-900/80 backdrop-blur-sm overflow-hidden">
						<div className="overflow-x-auto">
							<table className="w-full text-left">
								<thead>
									<tr className="border-b border-slate-800/80">
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											Session ID
										</th>
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											File
										</th>
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											Attack Type
										</th>
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											Confidence
										</th>
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											Status
										</th>
										<th className="px-5 py-3 text-[11px] font-semibold uppercase tracking-wider text-slate-500">
											Timestamp
										</th>
									</tr>
								</thead>
								<tbody>
									{RECENT_ANALYSES.map((entry, idx) => (
										<motion.tr
											key={entry.id}
											initial={{ opacity: 0, x: -8 }}
											animate={{ opacity: 1, x: 0 }}
											transition={{ delay: 0.5 + idx * 0.06 }}
											className="border-b border-slate-800/40 last:border-b-0 hover:bg-slate-800/30 transition-colors duration-150 group cursor-pointer"
										>
											<td className="px-5 py-3.5">
												<span className="text-xs font-mono text-slate-400 group-hover:text-cyan-400 transition-colors">
													{entry.id}
												</span>
											</td>
											<td className="px-5 py-3.5">
												<span className="text-sm text-slate-300 group-hover:text-slate-100 transition-colors flex items-center gap-2">
													<FileIcon className="w-3.5 h-3.5 text-slate-500" />
													{entry.file}
												</span>
											</td>
											<td className="px-5 py-3.5">
												<span
													className={cn(
														"inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-semibold uppercase tracking-wider",
														severityBadgeClass(entry.severity)
													)}
												>
													{entry.attackType}
												</span>
											</td>
											<td className="px-5 py-3.5">
												<div className="flex items-center gap-2.5">
													<div className="w-24 h-1.5 bg-slate-800 rounded-full overflow-hidden">
														<motion.div
															initial={{ width: 0 }}
															animate={{ width: `${entry.confidence}%` }}
															transition={{ duration: 0.7, delay: 0.6 + idx * 0.08 }}
															className={cn(
																"h-full rounded-full",
																entry.confidence >= 90
																	? "bg-emerald-500"
																	: entry.confidence >= 70
																		? "bg-amber-500"
																		: "bg-red-500"
															)}
														/>
													</div>
													<span className="text-xs font-mono text-slate-400 w-9 text-right">
														{entry.confidence}%
													</span>
												</div>
											</td>
											<td className="px-5 py-3.5">
												<span className="inline-flex items-center gap-1.5 text-xs text-slate-400">
													<span className="w-1.5 h-1.5 rounded-full bg-emerald-500 shadow-[0_0_6px_rgba(34,197,94,0.5)]" />
													{entry.status}
												</span>
											</td>
											<td className="px-5 py-3.5">
												<span className="text-xs text-slate-500 font-mono">
													{entry.timestamp}
												</span>
											</td>
										</motion.tr>
									))}
								</tbody>
							</table>
						</div>
					</div>
				</motion.div>
			</motion.div>
		</AppShell>
	);
}
