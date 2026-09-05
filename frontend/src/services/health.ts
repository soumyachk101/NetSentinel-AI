import { checkHealth } from "@/lib/api";

export interface HealthStatus {
	status: string;
	model_loaded: boolean;
	uptime: number;
}

export async function check(): Promise<HealthStatus> {
	return checkHealth();
}
