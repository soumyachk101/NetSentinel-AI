"use client";

import { useState, useRef, useEffect, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { ShieldIcon, ScanIcon } from "@/lib/icons";
import { cn } from "@/lib/utils";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { FileUploadZone } from "@/components/features/FileUploadZone";
import { AttackTypeCard } from "@/components/features/AttackTypeCard";
import { KillChainVisualizer } from "@/components/features/KillChainVisualizer";
import { FeatureContributions } from "@/components/features/FeatureContributions";
import { runAnalysis, getAnalysisResult, getStatus } from "@/services/analysis";
import type { AnalysisResponse } from "@/types";
import { KILL_CHAIN_STAGES } from "@/constants/api";

type AnalysisState = "idle" | "uploading" | "processing" | "done" | "error";

// Realistic demo data matching the spec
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

export default function AnalyzePage() {
 const [file, setFile] = useState<File | null>(null);
 const [analysisState, setAnalysisState] = useState<AnalysisState>("idle");
 const [result, setResult] = useState<AnalysisResponse | null>(null);
 const [error, setError] = useState<string | null>(null);
 const [progress, setProgress] = useState(0);
 const [sessionId, setSessionId] = useState<string | null>(null);
 const pollRef = useRef<ReturnType<typeof setInterval> | null>(null);
 const progressIntervalRef = useRef<ReturnType<typeof setInterval> | null>(null);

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

 // Uploading state: animate progress 0->90 over ~2 seconds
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
 // Trigger the upload after reaching processing state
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

 // Processing state: poll status with progress 90->99
 useEffect(() => {
 if (analysisState !== "processing" || !sessionId) return;

 let attempts = 0;
 const maxAttempts = 60;

 // Animate progress from 90 toward 99
 progressIntervalRef.current = setInterval(() => {
 setProgress((prev) => {
 if (prev < 99) {
 const next = prev + 1;
 return Math.min(next, 99);
 }
 return prev;
 });
 }, 1000);

 // Poll the status endpoint
 pollRef.current = setInterval(async () => {
 attempts++;
 try {
 const statusData = await getStatus(sessionId);
 if (statusData.status === "done" || statusData.status === "completed") {
 clearAllIntervals();
 setProgress(100);

 try {
 const fullResult = await getAnalysisResult(sessionId);
 setResult(fullResult);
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
 // Transient network error — continue polling
 }

 if (attempts >= maxAttempts) {
 clearAllIntervals();
 setError("Analysis timed out. The server did not respond in time.");
 setAnalysisState("error");
 }
 }, 1500);

 function clearAllIntervals() {
 if (pollRef.current) {
 clearInterval(pollRef.current);
 pollRef.current = null;
 }
 if (progressIntervalRef.current) {
 clearInterval(progressIntervalRef.current);
 progressIntervalRef.current = null;
 }
 }

 return () => {
 clearAllIntervals();
 };
 // eslint-disable-next-line react-hooks/exhaustive-deps
 }, [analysisState, sessionId]);

 function handleLoadDemo() {
 // Clean up any existing polling
 if (pollRef.current) clearInterval(pollRef.current);
 if (progressIntervalRef.current) clearInterval(progressIntervalRef.current);

 setFile(null);
 setError(null);
 setResult(null);
 setSessionId(DEMO_RESULT.session_id);
 setAnalysisState("processing");
 setProgress(0);

 // Simulate realistic progress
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

 // Convert probability distribution to chart data format
 const probabilityData = result
 ? Object.entries(result.probability_distribution).map(([label, probability]) => ({
 label,
 probability,
 }))
 : [];

 // Find kill chain index for the result
 const killChainIndex = result
 ? KILL_CHAIN_STAGES.findIndex(
 (s) => s.toLowerCase() === result.kill_chain_stage.toLowerCase()
 )
 : 0;

 return (
 <AppShell>
 <div className="space-y-6">
 {/* Page header */}
 <div>
 <h1 className="text-3xl font-bold text-gradient tracking-tight">
 Attack Forecasting
 </h1>
 <p className="text-sm text-slate-400 mt-2 max-w-2xl">
 Upload network traffic data to identify attack patterns, classify threats using machine learning,
 and map attacker progression through the MITRE ATT&CK kill chain.
 </p>
 </div>

 <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
 {/* Left column — upload zone and controls */}
 <div className="lg:col-span-1 space-y-4">
 <Card title="Input Data" subtitle="Upload a PCAP, CSV, or log file">
 <div className="space-y-4">
 <FileUploadZone onFileSelect={handleFileSelect} currentFile={file} disabled={isBusy} />
 <div className="flex flex-col gap-2">
 <Button onClick={() => {}} disabled={!file || isBusy} loading={isBusy} className="w-full">
 {isBusy ? "Processing..." : "Run Analysis"}
 </Button>
 <Button onClick={handleLoadDemo} disabled={isBusy} variant="outline" className="w-full">
 Load Demo Data
 </Button>
 </div>
 </div>
 </Card>

 {/* Progress card during upload/processing */}
 {(analysisState === "uploading" || analysisState === "processing") && (
 <Card>
 <div className="space-y-3">
 <div className="flex items-center justify-between text-sm">
 <span className="text-slate-300 flex items-center gap-2">
 {analysisState === "uploading" ? (
 <>
 <svg className="h-4 w-4 text-cyan-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
 </svg>
 Uploading file...
 </>
 ) : (
 <>
 <svg className="h-4 w-4 text-cyan-400 animate-spin" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M16.023 9.348c4.87.275 4.894 3.346 4.894 3.346s-2.392.113-4.87.275C15.346 15.08 15.2 18 15.2 18l-5.2-8.652c.275-4.87 3.346-4.894 3.346-4.894s.113-2.392.275-4.87C10.58 1.346 7.6 1.2 7.6 1.2l8.652 5.2c-.275 4.87-3.346 4.894-3.346 4.894z" />
 </svg>
 Analyzing traffic patterns...
 </>
 )}
 </span>
 <span className="text-cyan-400 font-mono font-medium">{progress}%</span>
 </div>
 <div className="w-full h-2 bg-slate-800 rounded-full overflow-hidden">
 <motion.div
 className="h-full bg-cyan-500 rounded-full"
 style={{ width: `${progress}%` }}
 transition={{ duration: 0.3 }}
 />
 </div>
 <p className="text-xs text-slate-500">
 {analysisState === "uploading"
 ? "Uploading and parsing network capture..."
 : "Extracting features, classifying traffic, generating explanations..."}
 </p>
 </div>
 </Card>
 )}
 </div>

 {/* Right column — state-dependent content */}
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
 <Card>
 <div className="text-center py-16">
 <div className="inline-flex items-center justify-center mb-4 relative">
 <div className="absolute inset-0 blur-2xl bg-cyan-500/15 rounded-full" />
 <ShieldIcon className="h-20 w-20 text-cyan-400 opacity-60 relative" />
 </div>
 <p className="text-lg font-medium text-slate-200">Ready to analyze</p>
 <p className="text-sm text-slate-500 mt-1 max-w-md mx-auto">
 Upload a network capture file or load demo data to begin attack forecasting.
 </p>
 </div>
 </Card>
 </motion.div>
 )}

 {/* Error state */}
 {analysisState === "error" && error && (
 <motion.div
 key="error"
 initial={{ opacity: 0, y: 8 }}
 animate={{ opacity: 1, y: 0 }}
 exit={{ opacity: 0, y: -8 }}
 transition={{ duration: 0.3 }}
 >
 <Card className="border-red-500/40 bg-red-500/5">
 <div className="flex items-start gap-4">
 <div className="flex-shrink-0 mt-0.5">
 <svg className="h-6 w-6 text-red-400" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M12 9v3.75m9-.75a9 9 0 11-18 0 9 9 0 0118 0zm-9 3.75h.008v.008H12v-.008z" />
 </svg>
 </div>
 <div className="flex-1">
 <p className="text-red-400 font-medium">Analysis Failed</p>
 <p className="text-sm text-slate-400 mt-1">{error}</p>
 </div>
 <Button onClick={resetToIdle} variant="outline" size="sm">
 Retry
 </Button>
 </div>
 </Card>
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
 <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
 <div className="h-4 w-32 bg-slate-700/40 rounded animate-pulse" />
 <div className="h-3 w-full bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-5/6 bg-slate-700/30 rounded animate-pulse" />
 </div>
 <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
 <div className="h-4 w-40 bg-slate-700/40 rounded animate-pulse" />
 <div className="h-3 w-full bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-3/4 bg-slate-700/30 rounded animate-pulse" />
 </div>
 <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
 <div className="h-4 w-36 bg-slate-700/40 rounded animate-pulse" />
 <div className="h-3 w-full bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-2/3 bg-slate-700/30 rounded animate-pulse" />
 </div>
 <div className="rounded-xl border border-slate-800 bg-slate-900/50 p-5 space-y-3">
 <div className="h-4 w-28 bg-slate-700/40 rounded animate-pulse" />
 <div className="h-3 w-full bg-slate-700/30 rounded animate-pulse" />
 <div className="h-3 w-4/6 bg-slate-700/30 rounded animate-pulse" />
 </div>
 </motion.div>
 )}

 {/* Done state — results */}
 {analysisState === "done" && result && (
 <motion.div
 key="done"
 initial={{ opacity: 0, y: 8 }}
 animate={{ opacity: 1, y: 0 }}
 exit={{ opacity: 0, y: -8 }}
 transition={{ duration: 0.3 }}
 className="grid grid-cols-1 lg:grid-cols-3 gap-4"
 >
 {/* Left: AttackTypeCard (1/3) */}
 <div className="lg:col-span-1">
 <AttackTypeCard
 attackType={result.attack_type}
 confidence={result.confidence}
 killChainStage={result.kill_chain_stage}
 />
 </div>

 {/* Right: detail cards (2/3) */}
 <div className="lg:col-span-2 grid grid-cols-1 gap-4">
 <KillChainVisualizer
 currentStage={killChainIndex >= 0 ? killChainIndex : 0}
 stages={KILL_CHAIN_STAGES}
 />
 <ProbabilityChart
 data={Object.entries(result.probability_distribution ?? {}).map(([label, probability]) => ({
 label,
 probability: probability as number,
 }))}
 />

 {result.top_features && result.top_features.length > 0 && (
 <FeatureContributions features={result.top_features} />
 )}
 {result.mitigation_steps && result.mitigation_steps.length > 0 && (
 <MitigationSteps steps={result.mitigation_steps} />
 )}
 </div>
 </motion.div>
 )}
 </AnimatePresence>
 </div>
 </div>
 </div>
 </AppShell>
 );
}
