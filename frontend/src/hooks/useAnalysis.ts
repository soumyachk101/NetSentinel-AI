"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { analyzeTraffic, getAnalysisResult } from "@/services/analysis";
import { getHistory } from "@/services/history";

export function useAnalysis() {
	const queryClient = useQueryClient();

	const mutation = useMutation({
		mutationFn: ({ file, demoMode }: { file?: File; demoMode: boolean }) =>
			analyzeTraffic(file!, demoMode),
		onSuccess: (data) => {
			queryClient.setQueryData(["analysis", data.session_id], data);
		},
	});

	return {
		mutate: mutation.mutate,
		mutateAsync: mutation.mutateAsync,
		isLoading: mutation.isPending,
		error: mutation.error,
		data: mutation.data,
		reset: mutation.reset,
	};
}

export function useAnalysisResult(sessionId: string | undefined) {
	return useQuery({
		queryKey: ["analysis", sessionId],
		queryFn: () => getAnalysisResult(sessionId!),
		enabled: !!sessionId,
		staleTime: 5 * 60 * 1000,
		retry: 1,
	});
}

export function useHistory() {
	return useQuery({
		queryKey: ["history"],
		queryFn: getHistory,
		staleTime: 5 * 60 * 1000,
		retry: 1,
	});
}

export function useFeatureImportance(sessionId: string | undefined) {
	return useQuery({
		queryKey: ["featureImportance", sessionId],
		queryFn: () => getAnalysisResult(sessionId!),
		enabled: !!sessionId,
		staleTime: 5 * 60 * 1000,
		retry: 1,
	});
}
