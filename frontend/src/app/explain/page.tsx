"use client";

import { useState, useMemo } from "react";
import { motion } from "framer-motion";
import { AppShell } from "@/components/layout/AppShell";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { FeatureContributionChart } from "@/components/charts/FeatureContributionChart";
import { ChartSkeleton } from "@/components/ui/LoadingSkeleton";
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
					<h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white font-['Space_Grotesk',sans-serif] uppercase">
						Explainable AI Engine
					</h1>
					<p className="text-xs sm:text-sm font-mono text-zinc-400 mt-2 max-w-2xl">
						SHAP feature attribution waterfalls &amp; LIME local perturbation reasoning
					</p>
				</div>

				{/* Session selector */}
				<Card title="SESSION" subtitle="Load an explanation by session ID">
					<div className="flex flex-col sm:flex-row gap-3">
						<div className="relative flex-1">
							<svg className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-zinc-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
								<circle cx="11" cy="11" r="7" />
								<line x1="16" y1="16" x2="21" y2="21" />
							</svg>
							<input
								type="text"
								value={sessionId}
								onChange={(e) => setSessionId(e.target.value)}
								onKeyDown={(e) => e.key === "Enter" && handleSubmit()}
								placeholder="Enter session ID..."
								className="w-full pl-10 pr-3 py-2 text-sm bg-black/60 border border-white/10 text-zinc-100 placeholder-zinc-500 focus:border-[#c81b1c] focus:ring-1 focus:ring-[#c81b1c]/50"
							/>
						</div>
						<Button onClick={handleSubmit} disabled={!sessionId.trim()}>
							Load Explanation
						</Button>
					</div>

					{/* Sample sessions */}
					<div className="mt-3 flex flex-wrap items-center gap-2">
						<span className="text-[11px] font-mono text-zinc-500 uppercase tracking-wider">Try:</span>
						{SAMPLE_SESSIONS.map((id) => (
							<button
								key={id}
								onClick={() => handleSampleSelect(id)}
								className="text-[11px] font-mono px-2 py-1 bg-white/[0.04] text-zinc-400 hover:text-[#c81b1c] border border-white/10 hover:border-[#c81b1c]/40 transition-colors"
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
					<Card>
						<p className="text-red-400 text-sm font-mono">Failed to load explanation: {error.message}</p>
						<Button onClick={handleSubmit} variant="outline" size="sm" className="mt-3">
							Retry
						</Button>
					</Card>
				)}

				{/* Empty state — no submission yet */}
				{!isLoading && !submitted && (
					<Card>
						<div className="text-center py-10 sm:py-16">
							<div className="w-12 h-12 mx-auto mb-4 border border-white/10 flex items-center justify-center text-zinc-600">
								<svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
									<path strokeLinecap="round" strokeLinejoin="round" d="M3.75 13.5l10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75z" />
								</svg>
							</div>
							<p className="text-sm font-medium text-zinc-300 font-['Space_Grotesk',sans-serif]">
								Select a session to view explanation
							</p>
							<p className="text-xs font-mono text-zinc-500 mt-2 max-w-sm mx-auto">
								Enter a session ID from a completed analysis or try a sample above.
							</p>
						</div>
					</Card>
				)}

				{/* No data for session */}
				{!isLoading && submitted && !error && !explanation && (
					<Card>
						<p className="text-xs font-mono text-zinc-400">
							No explanation available for this session. The analysis may still be processing.
						</p>
					</Card>
				)}

				{/* Explanation content */}
				{!isLoading && !error && explanation && (
					<div className="space-y-6">
						{/* Explanation text */}
						<Card title="INTERPRETATION" subtitle="Human-readable model reasoning">
							<p className="text-xs sm:text-sm text-zinc-300 leading-relaxed font-mono">
								{explanation.text_explanation}
							</p>
						</Card>

						{/* Tab switcher + feature charts */}
						<Card>
							{/* Tab header */}
							<div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-5">
								<h3 className="text-sm font-semibold text-white font-['Space_Grotesk',sans-serif] uppercase tracking-wider">
									Feature Importance
								</h3>
								<div className="flex rounded-none border border-white/10 overflow-hidden">
									<button
										onClick={() => setActiveTab("lime")}
										className={`
											px-4 py-1.5 text-xs font-mono font-bold transition-colors border-r border-white/10
											${activeTab === "lime"
												? "bg-[#c81b1c] text-white"
												: "bg-black/60 text-zinc-400 hover:text-zinc-200"}
										`}
									>
										LIME
									</button>
									<button
										onClick={() => setActiveTab("shap")}
										className={`
											px-4 py-1.5 text-xs font-mono font-bold transition-colors
											${activeTab === "shap"
												? "bg-[#c81b1c] text-white"
												: "bg-black/60 text-zinc-400 hover:text-zinc-200"}
										`}
									>
										SHAP
									</button>
								</div>
							</div>

							{/* Feature search */}
							<div className="relative mb-4">
								<svg className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-zinc-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
									<circle cx="11" cy="11" r="7" />
									<line x1="16" y1="16" x2="21" y2="21" />
								</svg>
								<input
									type="text"
									value={searchQuery}
									onChange={(e) => setSearchQuery(e.target.value)}
									placeholder="Filter features..."
									className="w-full pl-10 pr-3 py-2 text-sm bg-black/60 border border-white/10 text-zinc-100 placeholder-zinc-500 focus:border-[#c81b1c] focus:ring-1 focus:ring-[#c81b1c]/50"
								/>
							</div>

							{activeFeatures.length === 0 ? (
								<p className="text-xs font-mono text-zinc-500 text-center py-8">
									{searchQuery ? "No features match your filter." : "No feature data available."}
								</p>
							) : (
								<FeatureContributionChart topFeatures={activeFeatures} />
							)}
						</Card>

						{/* LIME and SHAP side by side for comparison */}
						{explanation.lime_explanation?.length > 0 && explanation.shap_values?.length > 0 && (
							<div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
								<Card title="LIME" subtitle="Local interpretable model-agnostic explanations">
									<p className="text-[11px] font-mono text-zinc-500 mb-4 uppercase tracking-wider">
										Linear approximation of model behavior around this prediction.
									</p>
									<div className="space-y-3">
										{explanation.lime_explanation.map((item) => {
											const absVal = Math.abs(item.contribution);
											const pct = Math.min(absVal * 100, 100);
											const isAttack = item.contribution > 0;
											return (
												<div key={item.feature}>
													<div className="flex items-center justify-between text-xs mb-1">
														<span className="font-mono text-zinc-300 truncate max-w-[60%]">{item.feature}</span>
														<span className={`font-mono font-bold ${isAttack ? "text-[#c81b1c]" : "text-emerald-400"}`}>
															{isAttack ? "+" : "-"}{absVal.toFixed(3)}
														</span>
													</div>
													<div className="h-1.5 w-full bg-white/[0.06] overflow-hidden">
														<div
															className={`h-full ${isAttack ? "bg-[#c81b1c]" : "bg-emerald-500"}`}
															style={{ width: `${pct}%` }}
														/>
													</div>
												</div>
											);
										})}
									</div>
								</Card>

								<Card title="SHAP" subtitle="SHapley Additive exPlanations">
									<p className="text-[11px] font-mono text-zinc-500 mb-4 uppercase tracking-wider">
										Fair attribution of each feature&apos;s contribution to the prediction.
									</p>
									<div className="space-y-3">
										{explanation.shap_values.map((item) => {
											const absVal = Math.abs(item.contribution);
											const pct = Math.min(absVal * 100, 100);
											const isAttack = item.contribution > 0;
											return (
												<div key={item.feature}>
													<div className="flex items-center justify-between text-xs mb-1">
														<span className="font-mono text-zinc-300 truncate max-w-[60%]">{item.feature}</span>
														<span className={`font-mono font-bold ${isAttack ? "text-[#c81b1c]" : "text-emerald-400"}`}>
															{isAttack ? "+" : "-"}{absVal.toFixed(3)}
														</span>
													</div>
													<div className="h-1.5 w-full bg-white/[0.06] overflow-hidden">
														<div
															className={`h-full ${isAttack ? "bg-[#c81b1c]" : "bg-emerald-500"}`}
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
