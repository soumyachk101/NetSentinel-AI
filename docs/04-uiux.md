# UI/UX Design Document

## SIH26153 — AI based Network Attack Forecasting from Network Traffic Data

---

## 1. Design Philosophy

The dashboard should feel like a **SOC command center** — dark theme, real-time data, clear visual hierarchy. The user should immediately understand the network's security posture at a glance, then drill down into details.

### Design Principles
1. **Information hierarchy**: Threat level → overview → details
2. **Color semantics**: Green=safe, Yellow=warning, Orange=threat, Red=critical
3. **Real-time feel**: Animated probability timelines, live-updating metrics
4. **Explainability first**: Every prediction must have a visible "why"

---

## 2. Color Palette

```
Dark Theme (SOC-style):
- Background: #0a0e17 (deep navy-black)
- Surface: #131a2b (card backgrounds)
- Border: #1e2a3a
- Text Primary: #e2e8f0 (light gray)
- Text Secondary: #94a3b8 (muted gray)
- Accent Blue: #3b82f6 (links, highlights)
- Safe Green: #22c55e
- Warning Yellow: #eab308
- Threat Orange: #f97316
- Critical Red: #ef4444
- MITRE Purple: #a855f7
```

---

## 3. Page Layout

```
┌──────────────────────────────────────────────────────────┐
│ 🔒 NetSentinel AI [Upload PCAP] [⚙️] │ ← Header
├──────────┬──────────┬──────────┬──────────┬─────────────┤
│ THREAT │ ACTIVE │ ATTACK │ MODEL │ DATASET │
│ LEVEL │ FLOWS │ STAGE │ CONF. │ PROCESSED │
│ 🔴 HIGH │ 12,847 │ Lat.Mov │ 87% │ 2.3 GB │ ← KPIs
├──────────┴──────────┴──────────┴──────────┴─────────────┤
│ │
│ ┌─────────────────────┐ ┌──────────────────────────┐ │
│ │ Network Topology │ │ MITRE ATT&CK Stage │ │
│ │ Visualization │ │ Prediction Timeline │ │
│ │ (vis.js/cytoscape) │ │ (Plotly time-series) │ │
│ │ │ │ │ │
│ │ Nodes=Hosts, │ │ Infiltration Prob: │ │
│ │ Edges=Flows, │ │ 0% ──────── 85% ── 100% │ │
│ │ Color=Risk │ │ │ │
│ └─────────────────────┘ └──────────────────────────┘ │
│ │
│ ┌──────────────────────────────────────────────────────┐│
│ │ Infiltration Probability Timeline ││
│ │ (Plotly line chart: time → probability) ││
│ │ with threshold zones (green/yellow/orange/red) ││
│ └──────────────────────────────────────────────────────┘│
│ │
│ ┌────────────────────────┐ ┌────────────────────────┐ │
│ │ Feature Importance │ │ Flagged Flows Table │ │
│ │ (SHAP bar chart) │ │ (sorted by risk) │ │
│ │ Top contributing │ │ src→dst | stage | prob │ │
│ │ features for latest │ │ ─────────────────── │ │
│ │ prediction │ │ ... │ │
│ └────────────────────────┘ └────────────────────────┘ │
└──────────────────────────────────────────────────────────┘
```

---

## 4. Key Components

### 4.1 Threat Level Indicator
- Large circular gauge (red/yellow/green)
- Shows overall network risk
- Pulsing animation when HIGH

### 4.2 Network Topology Map
- Interactive graph using vis.js or Cytoscape.js
- Nodes = IP addresses (colored by risk score)
- Edges = active flows (thickness = traffic volume)
- Hover → show flow details
- Click → drill down to flow analysis

### 4.3 MITRE ATT&CK Stage Timeline
- Horizontal bar showing current predicted stage
- Color-coded: Recon(blue) → Init Access(yellow) → Lat Mov(orange) → C2(red) → Exfil(critical)
- Timeline slider to view predictions at different time windows

### 4.4 Infiltration Probability Chart
- Time-series line chart (Plotly)
- Y-axis: probability 0-100%
- Threshold zones as colored background bands
- Annotations at peak threat moments

### 4.5 Feature Importance Panel
- Horizontal bar chart (SHAP values)
- Color-coded bars (positive=increasing risk, negative=decreasing)
- Tooltips with exact SHAP values

### 4.6 Flagged Flows Table
- Sortable table
- Columns: Source IP, Dest IP, Port, Protocol, Attack Stage, Probability, Top Feature
- Row color based on threat level

---

## 5. User Flows

### Flow 1: Upload & Analyze
1. User uploads PCAP/CSV file
2. System shows progress bar (Feature Extraction → Model Inference → Results)
3. Results appear on dashboard with all visualizations
4. User can download PDF report

### Flow 2: Explore Prediction
1. User clicks on a flagged prediction
2. Side panel opens with detailed explanation
3. SHAP chart shows feature contributions
4. User can see which flows triggered the alert

---

## 6. Responsive Design
- Desktop-first (primary use case: SOC analyst workstation)
- Tablet: stacked layout, collapsible panels
- Mobile: essential metrics only, simplified timeline

---

## 7. Accessibility
- High contrast text on dark backgrounds
- Keyboard navigation support
- Screen reader labels on all charts
- Color-blind safe palette (patterns + colors)
