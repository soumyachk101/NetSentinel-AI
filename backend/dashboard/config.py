"""NetSentinel AI - Dashboard configuration."""
PAGE_TITLE = "NetSentinel AI - SOC Command Center"
PAGE_ICON = "🛡"
LAYOUT = "wide"
INITIAL_SIDEBAR_STATE = "expanded"
BACKGROUND = "#0a0e17"
SURFACE = "#131a2b"
SURFACE_HOVER = "#182034"
BORDER = "#1e2a3a"
BORDER_LIGHT = "#2a3a52"
TEXT_PRIMARY = "#e2e8f0"
TEXT_SECONDARY = "#94a3b8"
TEXT_MUTED = "#64748b"
ACCENT_BLUE = "#3b82f6"
ACCENT_BLUE_DIM = "rgba(59,130,246,0.15)"
SAFE_GREEN = "#22c55e"
WARNING_YELLOW = "#eab308"
THREAT_ORANGE = "#f97316"
CRITICAL_RED = "#ef4444"
MITRE_PURPLE = "#a855f7"
CHART_COLORS = {
	"safe": SAFE_GREEN,
	"warning": WARNING_YELLOW,
	"threat": THREAT_ORANGE,
	"critical": CRITICAL_RED,
	"accent": ACCENT_BLUE,
	"purple": MITRE_PURPLE,
	"surface": SURFACE,
	"border": BORDER,
}
CHART_SEQUENCE = [ACCENT_BLUE, SAFE_GREEN, WARNING_YELLOW, THREAT_ORANGE, CRITICAL_RED, MITRE_PURPLE, "#06b6d4", "#ec4899"]
THREAT_THRESHOLDS = {"safe": 0.30, "warning": 0.50, "threat": 0.70, "critical": 0.85}
MITRE_STAGES = ["Normal", "Reconnaissance", "Initial Access", "Lateral Movement", "Command & Control", "Exfiltration"]
MITRE_COLORS = ["#22c55e", "#3b82f6", "#eab308", "#f97316", "#ef4444", "#a855f7"]
MITRE_STAGE_COLORS = dict(zip(MITRE_STAGES, MITRE_COLORS))
MITRE_TECHNIQUES = {"Reconnaissance": ["T1595", "T1592", "T1046"], "Initial Access": ["T1566", "T1190", "T1078"], "Lateral Movement": ["T1021", "T1020", "T1570"], "Command & Control": ["T1071", "T1105", "T1059"], "Exfiltration": ["T1041", "T1048", "T1567"]}
MAX_FILE_SIZE_MB = 500
ANALYSIS_TIMEOUT_SECONDS = 60
API_BASE_URL = "http://localhost:8000"
