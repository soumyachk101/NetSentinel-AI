import type { AnalysisApiResult } from "@/types";

export async function analyzeTraffic(
	file: File,
	demoMode: boolean,
): Promise<{ session_id: string; status: string; timestamp: string }> {
	const { runAnalysis } = await import("@/lib/api");
	const formData = new FormData();
	if (demoMode) {
		formData.append("demo_mode", "true");
	} else if (file) {
		formData.append("file", file);
	}
	return runAnalysis(formData);
}

export async function getAnalysisResult(sessionId: string): Promise<AnalysisApiResult> {
	const { getAnalysisResult: fetchAnalysisResult } = await import("@/lib/api");
	return fetchAnalysisResult(sessionId);
}

export async function getDemoAnalysis(): Promise<AnalysisApiResult> {
	const { getAnalysisResult: fetchAnalysisResult } = await import("@/lib/api");
	return fetchAnalysisResult("demo");
}
