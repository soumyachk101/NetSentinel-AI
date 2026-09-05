"use client";

import { AnalysisResponse } from "../../types";
import { Card } from "../ui/Card";

interface AttackTypeCardProps {
 result: AnalysisResponse;
}

const KILL_CHAIN_STAGES = [
 "Reconnaissance",
 "Weaponization",
 "Delivery",
 "Exploitation",
 "Installation",
 "Command and Control",
 "Actions on Objectives",
];

export function AttackTypeCard({ result }: AttackTypeCardProps) {
 const stageIndex = KILL_CHAIN_STAGES.findIndex((s) =>
 s.toLowerCase() === result.kill_chain_stage.toLowerCase()
 );

 return (
 <Card title="Detected Attack" subtitle="Primary classification">
 <div className="space-y-4">
 <div>
 <p className="text-3xl font-bold text-gray-900 dark:text-white">
 {result.attack_type}
 </p>
 <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
 Model confidence
 </p>
 </div>
 <div>
 <div className="flex justify-between text-sm mb-1">
 <span className="text-gray-600 dark:text-gray-300">Confidence</span>
 <span className="font-semibold text-gray-900 dark:text-white">
 {(result.confidence * 100).toFixed(1)}%
 </span>
 </div>
 <div className="h-2.5 w-full bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden">
 <div
 className="h-full bg-blue-600 rounded-full transition-all duration-500"
 style={{ width: `${result.confidence * 100}%` }}
 />
 </div>
 </div>
 <div>
 <p className="text-xs font-medium text-gray-500 dark:text-gray-400 mb-2">
 Kill Chain Stage
 </p>
 <div className="relative">
 <div className="flex items-center justify-between">
 {KILL_CHAIN_STAGES.map((stage, idx) => (
 <div key={stage} className="flex flex-col items-center">
 <div
 className={`w-2.5 h-2.5 rounded-full transition-colors ${
 idx <= stageIndex
 ? "bg-red-600 dark:bg-red-500"
 : "bg-gray-300 dark:bg-gray-600"
 }`}
 />
 {idx < KILL_CHAIN_STAGES.length - 1 && (
 <div
 className={`hidden sm:block absolute top-1 left-[10%] right-[10%] h-0.5 -z-10 ${
 idx < stageIndex
 ? "bg-red-600 dark:bg-red-500"
 : "bg-gray-300 dark:bg-gray-600"
 }`}
 style={{ left: `${(idx / (KILL_CHAIN_STAGES.length - 1)) * 80 + 10}%`, right: `${80 - (idx / (KILL_CHAIN_STAGES.length - 1)) * 80}%` }}
 />
 )}
 </div>
 ))}
 </div>
 <div className="mt-3 flex flex-wrap gap-1">
 {KILL_CHAIN_STAGES.map((stage, idx) => (
 <span
 key={stage}
 className={`text-[10px] px-1.5 py-0.5 rounded ${
 idx <= stageIndex
 ? "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
 : "bg-gray-100 text-gray-500 dark:bg-gray-700 dark:text-gray-400"
 }`}
 >
 {stage}
 </span>
 ))}
 </div>
 </div>
 </div>
 </div>
 </Card>
 );
}
