"use client";

import { AnalysisResponse } from "../../types";
import { Card } from "../ui/Card";

interface MitigationChecklistProps {
 steps: string[];
}

export function MitigationChecklist({ steps }: MitigationChecklistProps) {
 return (
 <Card title="Mitigation Steps" subtitle="Recommended actions">
 <ul className="space-y-2.5">
 {steps.map((step, idx) => (
 <li key={idx} className="flex gap-2.5">
 <span className="mt-0.5 flex-shrink-0 w-4 h-4 rounded border-2 border-green-600 dark:border-green-400 flex items-center justify-center">
 <svg
 className="w-3 h-3 text-green-600 dark:text-green-400"
 fill="none"
 stroke="currentColor"
 strokeWidth={3}
 viewBox="0 0 24 24"
 >
 <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
 </svg>
 </span>
 <span className="text-sm text-gray-700 dark:text-gray-300">
 {step}
 </span>
 </li>
 ))}
 </ul>
 </Card>
 );
}
