"use client";

import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";
import type {
 AnalysisApiResult,
 AnalysisResponse,
 ExplanationData,
 HistoryEntry,
 HealthResponse,
 ModelComparison,
 SessionDetails,
} from "@/types";
import { API_ENDPOINTS } from "@/constants/api";

export const api = axios.create({
 baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
 headers: {
 "Content-Type": "application/json",
 },
 timeout: 30_000,
});

api.interceptors.request.use(
 (config: InternalAxiosRequestConfig) => {
 if (!config.headers) return config;
 if (!(config.data instanceof FormData)) {
 (config.headers as Record<string, string>)["Content-Type"] = "application/json";
 }
 return config;
 },
 (error) => Promise.reject(error),
);

api.interceptors.response.use(
 (response) => response,
 (error: AxiosError) => {
 if (error.response?.status === 401) {
 if (typeof window !== "undefined") {
 window.location.href = "/";
 }
 }
 if (error.response && error.response.status >= 500) {
 if (typeof window !== "undefined") {
 const toast = (window as unknown as Record<string, unknown>).__toast;
 if (typeof toast === "function") {
 toast("Server error. Please try again later.", "error");
 } else {
 console.error("Server error:", error.response.data);
 }
 }
 }
 return Promise.reject(error);
 },
);

export async function runAnalysis(
 payload: FormData,
): Promise<{ session_id: string; status: string; timestamp: string }> {
 const { data } = await api.post<{ session_id: string; status: string; timestamp: string }>(
 API_ENDPOINTS.analyze,
 payload,
 {
 headers: { "Content-Type": "multipart/form-data" },
 },
 );
 return data;
}

export async function getAnalysisResult(
 sessionId: string,
): Promise<AnalysisApiResult> {
 const { data } = await api.get<AnalysisApiResult>(
 `${API_ENDPOINTS.results}/${encodeURIComponent(sessionId)}`,
 );
 return data;
}

export async function getStatus(
 sessionId: string,
): Promise<{ session_id: string; status: string; progress: number; current_step?: string }> {
 const { data } = await api.get(
 `${API_ENDPOINTS.status}/${encodeURIComponent(sessionId)}`,
 );
 return data;
}

export async function getHistory(): Promise<HistoryEntry[]> {
 const { data } = await api.get<HistoryEntry[]>(API_ENDPOINTS.history);
 return data;
}

export async function clearHistory(): Promise<void> {
 await api.delete(API_ENDPOINTS.history);
}

export async function getSessionDetails(
 sessionId: string,
): Promise<SessionDetails> {
 const { data } = await api.get<SessionDetails>(
 `${API_ENDPOINTS.history}/${encodeURIComponent(sessionId)}`,
 );
 return data;
}

export async function getFeatureImportance(
 sessionId: string,
): Promise<{ explanation: ExplanationData }> {
 const { data } = await api.get<{ explanation: ExplanationData }>(
 `${API_ENDPOINTS.explain}?session=${encodeURIComponent(sessionId)}`,
 );
 return data;
}

export async function getExplanation(sessionId: string): Promise<{ explanation: ExplanationData }> {
 return getFeatureImportance(sessionId);
}

export async function getModelComparison(): Promise<ModelComparison> {
 const { data } = await api.get<ModelComparison>(API_ENDPOINTS.modelCompare);
 return data;
}

export async function checkHealth(): Promise<HealthResponse> {
 const { data } = await api.get<HealthResponse>(API_ENDPOINTS.health);
 return data;
}

export async function getDatasets(): Promise<{
 datasets: Array<{
 id: string;
 name: string;
 description: string;
 flows: number;
 attacks: string[];
 }>;
}> {
 const { data } = await api.get(API_ENDPOINTS.datasets);
 return data;
}
