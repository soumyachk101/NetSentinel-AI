"use client";

import { useQuery } from "@tanstack/react-query";
import { getExplanation, getModelComparison } from "@/services/explain";

export function useExplanation(sessionId: string) {
 return useQuery({
 queryKey: ["explanation", sessionId],
 queryFn: () => getExplanation(sessionId),
 enabled: !!sessionId,
 });
}

export function useModelComparison() {
 return useQuery({
 queryKey: ["model-comparison"],
 queryFn: getModelComparison,
 refetchInterval: 60_000,
 });
}
