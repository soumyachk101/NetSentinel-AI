import { getHistory as fetchHistory, clearHistory as deleteHistory, getSessionDetails as fetchSessionDetails } from "@/lib/api";

export async function getHistory() {
	return fetchHistory();
}

export async function clearHistory() {
	return deleteHistory();
}

export async function getSessionDetails(sessionId: string) {
	return fetchSessionDetails(sessionId);
}
