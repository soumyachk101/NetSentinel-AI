export interface AnalysisRequest {
 session_id?: string;
 demo_mode?: boolean;
}

export interface AnalysisResult {
	session_id: string;
	timestamp: string;
	attack_type: string;
	confidence: number;
	kill_chain_stage: string;
	probability_distribution: Record<string, number>;
	feature_importance: FeatureVector[];
	mitigation_steps: string[];
	timeline: TimelineEvent[];
	top_features?: FeatureContribution[];
}

export interface FeatureVector {
	name: string;
	value: number;
	importance: number;
}

export interface FeatureContribution {
	feature: string;
	contribution: number;
	description?: string;
}

export interface AnalysisResponse {
	session_id: string;
	timestamp: string;
	attack_type: string;
	confidence: number;
	kill_chain_stage: string;
	probability_distribution: Record<string, number>;
	feature_importance: FeatureVector[];
	mitigation_steps: string[];
	timeline: TimelineEvent[];
	top_features: FeatureContribution[];
}

export interface ExplanationData {
	lime_explanation: FeatureContribution[];
	shap_values: FeatureContribution[];
	text_explanation: string;
}

export interface TimelineEvent {
	time: string;
	event: string;
	severity: "low" | "medium" | "high" | "critical";
}

export interface HistoryEntry {
	session_id: string;
	timestamp: string;
	attack_type: string;
	confidence: number;
	file_name?: string;
}

export interface HealthResponse {
	status: string;
	model_loaded: boolean;
	uptime: number;
}

export interface ModelComparison {
	models: ModelInfo[];
}

export interface ModelInfo {
	name: string;
	accuracy: number;
	precision: number;
	recall: number;
	f1_score: number;
}

export interface SessionDetails extends HistoryEntry {
	feature_importance: FeatureVector[];
	mitigation_steps: string[];
	timeline: TimelineEvent[];
	probability_distribution: Record<string, number>;
}

export interface AnalysisApiResult {
	session_id: string;
	attack_type: string;
	confidence: number;
	kill_chain_stage: string;
	probability_distribution: Record<string, number>;
	feature_importance: FeatureVector[];
	mitigation_steps: string[];
	timeline: TimelineEvent[];
}
