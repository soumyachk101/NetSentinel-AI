import { getFeatureImportance as fetchFeatureImportance, getModelComparison as fetchModelComparison } from "@/lib/api";

export async function getFeatureImportance(sessionId: string) {
	return fetchFeatureImportance(sessionId);
}

export async function getExplanation(sessionId: string) {
	return fetchFeatureImportance(sessionId);
}

export async function getModelComparison() {
	return fetchModelComparison();
}
