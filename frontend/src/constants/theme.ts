export const THEME = {
 colors: {
 primary: "#0a0e17",
 secondary: "#111827",
 card: "#111827",
 text: {
 primary: "#f1f5f9",
 secondary: "#94a3b8",
 muted: "#64748b",
 },
 accent: {
 cyan: "#06b6d4",
 green: "#22c55e",
 red: "#ef4444",
 amber: "#f59e0b",
 purple: "#8b5cf6",
 },
 border: "#1e293b",
 },
 killChainStages: [
 { name: "Reconnaissance", color: "#06b6d4" },
 { name: "Weaponization", color: "#3b82f6" },
 { name: "Delivery", color: "#8b5cf6" },
 { name: "Exploitation", color: "#f59e0b" },
 { name: "Installation", color: "#f97316" },
 { name: "C2", color: "#ef4444" },
 { name: "Actions", color: "#dc2626" },
 ],
 attackTypes: {
 benign: { label: "Benign", color: "#22c55e", severity: "low" },
 dos: { label: "DoS", color: "#f59e0b", severity: "medium" },
 ddos: { label: "DDoS", color: "#f97316", severity: "high" },
 portscan: { label: "Port Scan", color: "#ef4444", severity: "high" },
 bruteforce: { label: "Brute Force", color: "#dc2626", severity: "critical" },
 webattack: { label: "Web Attack", color: "#b91c1c", severity: "critical" },
 infiltration: { label: "Infiltration", color: "#7c2d12", severity: "critical" },
 bot: { label: "Botnet", color: "#991b1b", severity: "high" },
 },
 animation: {
 fast: "150ms",
 normal: "300ms",
 slow: "500ms",
 },
 zIndex: {
 base: 0,
 dropdown: 1000,
 sticky: 1100,
 modal: 1200,
 toast: 1300,
 },
};

export type KillChainStage = typeof THEME.killChainStages[number];
export type AttackTypeKey = keyof typeof THEME.attackTypes;
