"use client";

import { useQuery } from "@tanstack/react-query";
import { check } from "@/services/health";

export function useHealth() {
	return useQuery({
		queryKey: ["health"],
		queryFn: check,
		staleTime: 30_000,
		retry: 1,
		refetchInterval: 30_000,
		refetchIntervalInBackground: false,
	});
}
