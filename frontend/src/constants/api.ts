export const API_ENDPOINTS = {
 analyze: "/api/v1/analyze",
 status: "/api/v1/status",
 results: "/api/v1/results",
 history: "/api/v1/history",
 explain: "/api/v1/explain",
 health: "/api/v1/health",
 datasets: "/api/v1/datasets",
 modelCompare: "/api/v1/explain/models",
} as const;

export type ApiEndpoint = typeof API_ENDPOINTS[keyof typeof API_ENDPOINTS];

export const KILL_CHAIN_STAGES = [
 "Reconnaissance",
 "Weaponization",
 "Delivery",
 "Exploitation",
 "Installation",
 "Command & Control",
 "Actions on Objectives",
] as const;

export const ATTACK_TYPES = [
 "Benign",
 "DoS",
 "DDoS",
 "PortScan",
 "BruteForce",
 "WebAttack",
 "Infiltration",
 "Bot",
] as const;
