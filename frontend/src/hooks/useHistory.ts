"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { getHistory as fetchHistory, clearHistory as fetchClearHistory } from "@/services/history";
import type { HistoryEntry } from "@/types";

export function useHistory() {
 return useQuery({
 queryKey: ["history"],
 queryFn: async (): Promise<HistoryEntry[]> => {
 const data = await fetchHistory();
 return Array.isArray(data) ? data : [];
 },
 refetchInterval: 30_000,
 });
}

export function useClearHistory() {
 const queryClient = useQueryClient();

 return useMutation({
 mutationFn: fetchClearHistory,
 onSuccess: () => {
 queryClient.invalidateQueries({ queryKey: ["history"] });
 },
 });
}
