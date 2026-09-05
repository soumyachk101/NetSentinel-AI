"use client";

import { useState, useMemo } from "react";
import { motion } from "framer-motion";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { FeatureContributionChart } from "@/components/charts/FeatureContributionChart";
import { LoadingSkeleton, ChartSkeleton } from "@/components/ui/LoadingSkeleton";
import { useExplanation } from "@/hooks/useExplain";
import type { FeatureContribution } from "@/types";

type ExplanationTab = "lime" | "shap";

const SAMPLE_SESSIONS = [
 "demo-abc12345",
 "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
];

export default function ExplainPage() {
 const [sessionId, setSessionId] = useState("");
 const [submitted, setSubmitted] = useState(false);
 const [activeTab, setActiveTab] = useState<ExplanationTab>("lime");
 const [searchQuery, setSearchQuery] = useState("");

 const { data, isLoading, error } = useExplanation(sessionId);

 const explanation = data?.explanation;

 const handleSubmit = () => {
 if (sessionId.trim().length === 0) return;
 setSubmitted(true);
 };

 const handleSampleSelect = (id: string) => {
 setSessionId(id);
 setSubmitted(true);
 };

 const limeFeatures: FeatureContribution[] = useMemo(() => {
 if (!explanation?.lime_explanation) return [];
 let features = [...explanation.lime_explanation];
 if (searchQuery.trim()) {
 features = features.filter((f) =>
 f.feature.toLowerCase().includes(searchQuery.toLowerCase())
 );
 }
 return features;
 }, [explanation, searchQuery]);

 const shapFeatures: FeatureContribution[] = useMemo(() => {
 if (!explanation?.shap_values) return [];
 let features = [...explanation.shap_values];
 if (searchQuery.trim()) {
 features = features.filter((f) =>
 f.feature.toLowerCase().includes(searchQuery.toLowerCase())
 );
 }
 return features;
 }, [explanation, searchQuery]);

 const activeFeatures = activeTab === "lime" ? limeFeatures : shapFeatures;

 return (
 <AppShell>
 <div className="max-w-6xl mx-auto space-y-6">
 {/* Header */}
 <div>
 <h1 className="text-3xl font-bold text-gradient tracking-tight">
 Model Explainability
 </h1>
 <p className="text-sm text-slate-400 mt-2 max-w-2xl">
 Understand model predictions using LIME and SHAP post-hoc explainability methods.
 Examine which features most influenced each classification decision.
 </p>
 </div>

 {/* Session selector */}
 <Card title="Session">
 <div className="flex flex-col sm:flex-row gap-3">
 <div className="relative flex-1">
 <svg className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <circle cx="11" cy="11" r="7" />
 <line x1="16" y1="16" x2="21" y2="21" />
 </svg>
 <input
 type="text"
 value={sessionId}
 onChange={(e) => setSessionId(e.target.value)}
 onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
 placeholder="Enter session ID..."
 className="w-full pl-10 pr-3 py-2 text-sm bg-slate-800 border border-slate-700 rounded-lg text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
 />
 </div>
 <Button onClick={handleSubmit} disabled={!sessionId.trim()}>
 Load Explanation
 </Button>
 </div>

 {/* Sample sessions */}
 <div className="mt-3 flex flex-wrap items-center gap-2">
 <span className="text-xs text-slate-500">Try:</span>
 {SAMPLE_SESSIONS.map((id) => (
 <button
 key={id}
 onClick={() => handleSampleSelect(id)}
 className="text-xs font-mono px-2 py-1 rounded bg-slate-800 text-slate-400 hover:text-cyan-400 hover:bg-slate-700 transition-colors border border-slate-700"
 >
 {id.slice(0, 16)}...
 </button>
 ))}
 </div>
 </Card>

 {/* Loading state */}
 {isLoading && submitted && (
 <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
 <ChartSkeleton bars={6} />
 <ChartSkeleton bars={6} />
 </div>
 )}

 {/* Error */}
 {error && submitted && (
 <Card className="border-red-500/30">
 <p className="text-red-400 text-sm">Failed to load explanation: {error.message}</p>
 <Button onClick={handleSubmit} variant="outline" size="sm" className="mt-2">
 Retry
 </Button>
 </Card>
 )}

 {/* Empty state — no submission yet */}
 {!isLoading && !submitted && (
 <Card>
 <div className="text-center py-12">
 <svg className="h-12 w-12 text-slate-600 mx-auto mb-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
 <path strokeLinecap="round" strokeLinejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" />
 </svg>
 <p className="text-slate-400 font-medium">Select a session to view explanation</p>
 <p className="text-sm text-slate-500 mt-1">
 Enter a session ID from a completed analysis or try a sample above.
 </p>
 </div>
 </Card>
 )}

 {/* No data for session */}
 {!isLoading && submitted && !error && !explanation && (
 <Card>
 <p className="text-sm text-slate-400">No explanation available for this session. The analysis may still be processing.</p>
 </Card>
 )}

 {/* Explanation content */}
 {!isLoading && !error && explanation && (
 <div className="space-y-4 animate-fade-in-up">
 {/* Explanation text */}
 <Card title="Explanation" subtitle="Human-readable interpretation">
 <p className="text-sm text-slate-300 leading-relaxed">
 {explanation.text_explanation}
 </p>
 </Card>

 {/* Tab switcher + feature charts */}
 <Card>
 <div className="flex items-center justify-between mb-4">
 <h3 className="text-sm font-semibold text-slate-200">Feature Importance</h3>
 <div className="flex rounded-lg border border-slate-700 overflow-hidden">
 <button
 onClick={() => setActiveTab("lime")}
 className={`
 px-4 py-1.5 text-xs font-medium transition-colors
 ${activeTab === "lime"
 ? "bg-cyan-600 text-white"
 : "bg-slate-800 text-slate-400 hover:text-slate-200"}
 `}
 >
 LIME
 </button>
 <button
 onClick={() => setActiveTab("shap")}
 className={`
 px-4 py-1.5 text-xs font-medium transition-colors
 ${activeTab === "shap"
 ? "bg-cyan-600 text-white"
 : "bg-slate-800 text-slate-400 hover:text-slate-200"}
 `}
 >
 SHAP
 </button>
 </div>
 </div>

 {/* Feature search */}
 <div className="relative mb-4">
 <svg className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-slate-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
 <circle cx="11" cy="11" r="7" />
 <line x1="16" y1="16" x2="21" y2="21" />
 </svg>
 <input
 type="text"
 value={searchQuery}
 onChange={(e) => setSearchQuery(e.target.value)}
 placeholder="Filter features..."
 className="w-full pl-9 pr-3 py-2 text-sm bg-slate-800 border border-slate-700 rounded-lg text-slate-100 placeholder-slate-500 focus:border-cyan-500 focus:ring-1 focus:ring-cyan-500"
 />
 </div>

 {activeFeatures.length === 0 ? (
 <p className="text-sm text-slate-500 text-center py-6">No features match your filter.</p>
 ) : (
 <FeatureContributionChart topFeatures={activeFeatures} />
 )}
 </Card>

 {/* LIME and SHAP side by side for comparison */}
 {explanation.lime_explanation?.length > 0 && explanation.shap_values?.length > 0 && (
 <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
 <Card title="LIME" subtitle="Local interpretable model-agnostic explanations">
 <p className="text-xs text-slate-500 mb-3">
 Linear approximation of model behavior around this prediction.
 </p>
 <div className="space-y-2.5">
 {explanation.lime_explanation.map((item) => {
 const absVal = Math.abs(item.contribution);
 const pct = Math.min(absVal * 100, 100);
 const isAttack = item.contribution > 0;
 return (
 <div key={item.feature}>
 <div className="flex items-center justify-between text-xs mb-0.5">
 <span className="font-medium text-slate-300 truncate max-w-[60%]">{item.feature}</span>
 <span className={`font-mono font-semibold ${isAttack ? "text-red-400" : "text-green-400"}`}>
 {isAttack ? "+" : "-"}{absVal.toFixed(3)}
 </span>
 </div>
 <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
 <div
 className={`h-full rounded-full ${isAttack ? "bg-red-500" : "bg-green-500"}`}
 style={{ width: `${pct}%` }}
 />
 </div>
 </div>
 );
 })}
 </div>
 </Card>

 <Card title="SHAP" subtitle="SHapley Additive exPlanations">
 <p className="text-xs text-slate-500 mb-3">
 Fair attribution of each feature's contribution to the prediction.
 </p>
 <div className="space-y-2.5">
 {explanation.shap_values.map((item) => {
 const absVal = Math.abs(item.contribution);
 const pct = Math.min(absVal * 100, 100);
 const isAttack = item.contribution > 0;
 return (
 <div key={item.feature}>
 <div className="flex items-center justify-between text-xs mb-0.5">
 <span className="font-medium text-slate-300 truncate max-w-[60%]">{item.feature}</span>
 <span className={`font-mono font-semibold ${isAttack ? "text-red-400" : "text-green-400"}`}>
 {isAttack ? "+" : "-"}{absVal.toFixed(3)}
 </span>
 </div>
 <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
 <div
 className={`h-full rounded-full ${isAttack ? "bg-red-500" : "bg-green-500"}`}
 style={{ width: `${pct}%` }}
 />
 </div>
 </div>
 );
 })}
 </div>
 </Card>
 </div>
 )}
 </div>
 )}
 </div>
 </AppShell>
 );
}
