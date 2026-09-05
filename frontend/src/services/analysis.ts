import type {
	AnalysisResponse,
	HistoryEntry,
	SessionDetails,
	HealthResponse,
	ExplanationData,
	ModelComparison,
	AnalysisApiResult,
} from "@/types";

export async function analyzeTraffic(file: File, demoMode: boolean): Promise<AnalysisResponse> {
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
