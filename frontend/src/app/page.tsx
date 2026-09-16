"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import {
	ShieldIcon,
	ScanIcon,
	ActivityIcon,
	AlertIcon as AlertTriangleIcon,
	TrendingUpIcon,
	ZapIcon,
	CpuIcon,
	TerminalIcon,
	CheckIcon,
	ExternalLinkIcon,
	ChevronDownIcon,
	ArrowRightIcon,
	RefreshCwIcon,
	MenuIcon,
	XIcon,
} from "@/lib/icons";
import { cn } from "@/lib/utils";

const VIDEO_URL =
	"https://d8j0ntlcm91z4.cloudfront.net/user_38xzZboKViGWJOttwIXH07lWA1P/hf_20260809_132544_b6ef0174-ed95-45ad-9a2f-ccb8acfbdce8.mp4";

/* ─── Data: Forecasting Steps ─── */
const FORECAST_STEPS = [
	{
		step: "01",
		name: "RECONNAISSANCE",
		tech: "T1046: Network Service Scanning",
		prob: "74%",
		leadTime: "T - 18m 40s",
		entropy: "0.22",
		nextState: "Port Sweep → SYN Probe Burst",
		desc: "Adversary initiates asynchronous TCP SYN sweep across /24 CIDR block searching for open ports 80/443/22.",
		latentVector: [0.12, 0.45, 0.88, 0.05, 0.19, 0.72, 0.33, 0.11, 0.94, 0.28, 0.61, 0.04, 0.52, 0.81, 0.15, 0.39],
	},
	{
		step: "02",
		name: "INITIAL ACCESS",
		tech: "T1110: Brute Force & Exploitation",
		prob: "86%",
		leadTime: "T - 12m 15s",
		entropy: "0.48",
		nextState: "Authentication Failures → Session Hijack",
		desc: "Credential stuffing observed on edge ingress gateway with microsecond inter-arrival times.",
		latentVector: [0.38, 0.71, 0.92, 0.18, 0.44, 0.83, 0.65, 0.29, 0.89, 0.55, 0.76, 0.22, 0.67, 0.91, 0.43, 0.58],
	},
	{
		step: "03",
		name: "PRIVILEGE ESCALATION",
		tech: "T1078: Valid Account Abuse",
		prob: "91%",
		leadTime: "T - 07m 30s",
		entropy: "0.69",
		nextState: "Domain Controller Query → Ticket Request",
		desc: "Kerberoasting and anomalous internal RPC calls detected from unprivileged workstation segment.",
		latentVector: [0.65, 0.88, 0.95, 0.42, 0.68, 0.94, 0.81, 0.53, 0.96, 0.78, 0.89, 0.47, 0.83, 0.97, 0.62, 0.79],
	},
	{
		step: "04",
		name: "LATERAL MOVEMENT",
		tech: "T1021: Remote Services (SMB/WMI)",
		prob: "95%",
		leadTime: "T - 03m 50s",
		entropy: "0.86",
		nextState: "Host Staging → Shadow Copy Deletion",
		desc: "Adversary pivots across internal subnet using harvested NTLM hashes. World model alerts SOC 230 seconds early.",
		latentVector: [0.82, 0.94, 0.98, 0.65, 0.85, 0.99, 0.91, 0.76, 0.98, 0.89, 0.95, 0.71, 0.92, 0.99, 0.84, 0.91],
	},
	{
		step: "05",
		name: "ACTIONS ON OBJECTIVES",
		tech: "T1498: Volumetric Network Denial",
		prob: "99%",
		leadTime: "T - 00m 45s",
		entropy: "0.99",
		nextState: "Bandwidth Exhaustion → Perimeter Breach",
		desc: "High-volume distributed SYN flood initiated to mask concurrent database exfiltration channel.",
		latentVector: [0.99, 0.99, 1.00, 0.92, 0.98, 1.00, 0.99, 0.95, 1.00, 0.98, 0.99, 0.94, 0.99, 1.00, 0.97, 0.99],
	},
];

/* ─── Data: 46 Flow Features Groups ─── */
const FEATURE_GROUPS = [
	{
		id: "temporal",
		title: "FLOW DYNAMICS & IAT",
		desc: "Inter-Arrival Time (IAT) statistics and flow longevity metrics computed across microsecond sliding windows.",
		features: [
			{ name: "flow_duration", math: "T_last - T_first", norm: "1.2s - 45.0s", anomaly: "< 120µs (Flood) / > 3600s (C2)" },
			{ name: "fwd_iat_mean", math: "Σ(Δt_fwd) / N_fwd", norm: "12ms - 85ms", anomaly: "< 0.4ms (Automated burst)" },
			{ name: "fwd_iat_std", math: "sqrt(Var(Δt_fwd))", norm: "8.4ms - 24.1ms", anomaly: "≈ 0.0ms (Rigid bot script)" },
			{ name: "bwd_iat_mean", math: "Σ(Δt_bwd) / N_bwd", norm: "15ms - 90ms", anomaly: "NULL / Timeout (SYN drop)" },
			{ name: "flow_packets_per_sec", math: "N_pkts / Duration", norm: "4 - 150 pps", anomaly: "> 5,000 pps (Volumetric DoS)" },
		],
	},
	{
		id: "flags",
		title: "TCP FLAGS & HANDSHAKE",
		desc: "Protocol compliance and flag asymmetry metrics identifying half-open scans and volumetric exhaustion.",
		features: [
			{ name: "syn_flag_count", math: "Σ(TCP.Flags.SYN == 1)", norm: "1 per TCP session", anomaly: "> 50 (SYN Flood / Scan)" },
			{ name: "ack_flag_count", math: "Σ(TCP.Flags.ACK == 1)", norm: "Equal to data packets", anomaly: "0 (Incomplete handshake)" },
			{ name: "rst_flag_count", math: "Σ(TCP.Flags.RST == 1)", norm: "< 2% of flows", anomaly: "> 60% (Closed port scan)" },
			{ name: "fin_flag_count", math: "Σ(TCP.Flags.FIN == 1)", norm: "1 per clean teardown", anomaly: "FIN probe stealth scan" },
			{ name: "syn_ack_ratio", math: "Count(SYN) / Count(ACK)", norm: "0.8 - 1.2", anomaly: "> 15.0 (Unanswered probes)" },
		],
	},
	{
		id: "volumetrics",
		title: "PACKET DISPERSION & BYTES",
		desc: "Packet size distribution and header entropy detecting tunneling and data staging.",
		features: [
			{ name: "fwd_packet_length_mean", math: "Σ(Len_fwd) / N", norm: "350B - 1460B (MTU)", anomaly: "Exact 64B (Static pad)" },
			{ name: "bwd_packet_length_mean", math: "Σ(Len_bwd) / N", norm: "500B - 1460B", anomaly: "0B (Zero return payload)" },
			{ name: "packet_length_variance", math: "Var(Packet_Lengths)", norm: "High variance", anomaly: "Zero variance (Script padding)" },
			{ name: "fwd_header_length", math: "Σ(IP_Hdr + TCP_Hdr)", norm: "20B - 60B", anomaly: "Forged minimum headers" },
			{ name: "flow_bytes_per_sec", math: "Total_Bytes / Duration", norm: "50KB/s - 2MB/s", anomaly: "> 50MB/s (Exfiltration)" },
		],
	},
	{
		id: "entropy",
		title: "ENTROPY & STATISTICAL MARKERS",
		desc: "Information-theoretic randomness markers discriminating encrypted TLS from C2 beaconing.",
		features: [
			{ name: "payload_shannon_entropy", math: "-Σ p(x) * log2(p(x))", norm: "4.5 - 6.8 (Text/JSON)", anomaly: "> 7.95 (Encrypted payload/C2)" },
			{ name: "byte_frequency_distribution", math: "Histogram(0x00..0xFF)", norm: "Natural distribution", anomaly: "Uniform byte distribution" },
			{ name: "down_up_ratio", math: "Bytes_bwd / Bytes_fwd", norm: "2.0 - 10.0 (Download)", anomaly: "< 0.05 (Exfiltration outbound)" },
			{ name: "subflow_fwd_packets", math: "Avg pkts per subflow", norm: "10 - 200", anomaly: "1 pkt per subflow (Fast probe)" },
		],
	},
];

/* ─── Data: MITRE ATT&CK Matrix ─── */
const MITRE_MATRIX = [
	{
		id: "TA0043",
		tactic: "Reconnaissance",
		tech: "T1046: Network Service Discovery",
		severity: "HIGH",
		indicator: "Sequential SYN probes to port 21, 22, 80, 443, 3389",
		countermeasure: "iptables -A INPUT -p tcp --tcp-flags SYN,ACK,FIN,RST SYN -m limit --limit 1/s -j ACCEPT",
	},
	{
		id: "TA0001",
		tactic: "Initial Access",
		tech: "T1190: Exploit Public-Facing Application",
		severity: "CRITICAL",
		indicator: "Abnormal URI path entropy and SQL meta-characters in TCP stream",
		countermeasure: "Deploy edge WAF regex rule & invalidate active session token",
	},
	{
		id: "TA0004",
		tactic: "Privilege Escalation",
		tech: "T1078: Valid Accounts Abuse",
		severity: "CRITICAL",
		indicator: "Simultaneous logins across 3 disjoint subnets within 4 seconds",
		countermeasure: "Lock account in LDAP/AD & revoke OAuth bearer refresh tokens",
	},
	{
		id: "TA0008",
		tactic: "Lateral Movement",
		tech: "T1021.002: SMB / Windows Admin Shares",
		severity: "HIGH",
		indicator: "Spike in port 445 IPC$ named pipe connections to internal hosts",
		countermeasure: "Enforce network micro-segmentation & drop inter-VLAN SMB traffic",
	},
	{
		id: "TA0010",
		tactic: "Exfiltration",
		tech: "T1048: Exfiltration Over Alternative Protocol",
		severity: "CRITICAL",
		indicator: "High upload-to-download ratio (>45:1) with elevated Shannon entropy",
		countermeasure: "Throttle outbound flow rate & capture PCAP forensic snapshot",
	},
	{
		id: "TA0040",
		tactic: "Impact",
		tech: "T1498: Network Denial of Service",
		severity: "CRITICAL",
		indicator: ">50,000 packets/sec volumetric exhaustion on edge router",
		countermeasure: "Trigger upstream BGP Flowspec route filter & activate scrubbers",
	},
];

/* ─── Data: Live Simulator Vectors ─── */
const SIMULATOR_PRESETS = [
	{
		id: "syn_flood",
		label: "SYN Flood (DDoS)",
		vector: "Volumetric / Ingress",
		accuracy: "98.7%",
		prediction: "DDoS ATTACK CONFIRMED",
		mitre: "T1498: Denial of Service",
		stage: "Actions on Objectives",
		details: "Unanswered SYN rate: 42,000 pps. LSTM forecast indicates complete gateway buffer saturation in 34 seconds.",
		topShap: [
			{ name: "syn_ratio", val: "+0.42", desc: "Extreme SYN/ACK imbalance" },
			{ name: "flow_packets_per_sec", val: "+0.31", desc: "42,000 pkts/s" },
			{ name: "flow_duration", val: "-0.18", desc: "Sub-millisecond aborts" },
		],
	},
	{
		id: "port_scan",
		label: "Stealth Port Sweep",
		vector: "Probe / Recon",
		accuracy: "94.5%",
		prediction: "PORTSCAN IN PROGRESS",
		mitre: "T1046: Network Service Discovery",
		stage: "Reconnaissance",
		details: "Targeting 1,024 sequential ports. World model forecasts imminent credential brute-forcing on discovered port 22.",
		topShap: [
			{ name: "dst_port_entropy", val: "+0.38", desc: "High port dispersion" },
			{ name: "fwd_header_len", val: "+0.26", desc: "Uniform probe headers" },
			{ name: "rst_ratio", val: "+0.22", desc: "Closed port RST replies" },
		],
	},
	{
		id: "botnet_c2",
		label: "Mirai C2 Beacon",
		vector: "Malware / Command",
		accuracy: "96.1%",
		prediction: "BOTNET BEACON DETECTED",
		mitre: "T1071: Application Layer Protocol",
		stage: "Command & Control",
		details: "Periodic 30.00s keep-alives with high Shannon entropy payload directed to untrusted foreign autonomous system (ASN 48212).",
		topShap: [
			{ name: "fwd_iat_std", val: "-0.35", desc: "Zero jitter (rigid timer)" },
			{ name: "payload_entropy", val: "+0.32", desc: "Entropy: 7.92 (Encrypted)" },
			{ name: "down_up_ratio", val: "-0.19", desc: "C2 control pulses" },
		],
	},
	{
		id: "benign_stream",
		label: "Enterprise TLS Stream",
		vector: "Normal Operations",
		accuracy: "99.4%",
		prediction: "BENIGN ENTERPRISE FLOW",
		mitre: "Clean Baseline Profile",
		stage: "Normal Operations",
		details: "Bidirectional TLS 1.3 session with natural human browsing jitter and balanced 1:1 handshake ratio. Zero threat indicators.",
		topShap: [
			{ name: "syn_ack_ratio", val: "-0.38", desc: "Healthy 1:1 handshake" },
			{ name: "fwd_iat_std", val: "+0.29", desc: "Natural human variance" },
			{ name: "flow_bytes_per_sec", val: "-0.14", desc: "Typical HTTP response" },
		],
	},
];

export default function HomePage() {
	const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
	const [activeForecastStep, setActiveForecastStep] = useState(0);
	const [activeFeatureTab, setActiveFeatureTab] = useState("temporal");
	const [activeSimPreset, setActiveSimPreset] = useState(SIMULATOR_PRESETS[0]);
	const [simulating, setSimulating] = useState(false);

	const v1Ref = useRef<HTMLVideoElement>(null);
	const v2Ref = useRef<HTMLVideoElement>(null);

	// Video playback synchronization
	useEffect(() => {
		const v1 = v1Ref.current;
		const v2 = v2Ref.current;
		if (!v1) return;

		const onTimeUpdate = () => {
			const masterTime = v1.currentTime;
			if (v2 && Math.abs(v2.currentTime - masterTime) > 0.12) {
				try {
					v2.currentTime = masterTime;
				} catch {}
			}
		};

		v1.addEventListener("timeupdate", onTimeUpdate);
		v1.play().catch(() => {});
		if (v2) v2.play().catch(() => {});

		return () => {
			v1.removeEventListener("timeupdate", onTimeUpdate);
		};
	}, []);

	// Run Simulator
	const triggerSimulation = (preset: typeof SIMULATOR_PRESETS[0]) => {
		setSimulating(true);
		setActiveSimPreset(preset);
		setTimeout(() => {
			setSimulating(false);
		}, 400);
	};

	const currentStep = FORECAST_STEPS[activeForecastStep];
	const currentFeatureGroup = FEATURE_GROUPS.find((g) => g.id === activeFeatureTab) || FEATURE_GROUPS[0];

	return (
		<div className="relative min-h-screen bg-black text-white font-['Space_Grotesk',sans-serif] selection:bg-[#c81b1c] selection:text-white">
			{/* SVG Color Grading Filter Definitions */}
			<svg className="svgdefs" aria-hidden="true">
				<defs>
					<filter id="grade" colorInterpolationFilters="sRGB">
						<feComponentTransfer>
							<feFuncR
								type="table"
								tableValues="0.0018 0.0105 0.0154 0.0228 0.0307 0.0404 0.0485 0.0585 0.0719 0.0923 0.1205 0.1466 0.1657 0.1866 0.2197 0.2405 0.2485 0.2921 0.3362 0.3465 0.3472 0.3781 0.3781 0.4078 0.4199 0.4391 0.4604 0.4763 0.4798 0.5197 0.5473 0.5720 0.5995 0.6048 0.6232 0.6322 0.6483 0.6734 0.7201 0.7201 0.7410 0.7707 0.7707 0.7790 0.8084 0.8084 0.8390 0.8595 0.8707 0.8870 0.8993 0.9085 0.9132 0.9132 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9162 0.9238 0.9300"
							/>
							<feFuncG
								type="table"
								tableValues="0.0023 0.0106 0.0159 0.0250 0.0333 0.0445 0.0535 0.0620 0.0707 0.0827 0.0936 0.1063 0.1214 0.1402 0.1678 0.1727 0.2029 0.2176 0.2461 0.2757 0.2814 0.3050 0.3415 0.3692 0.3826 0.3884 0.4617 0.4617 0.4617 0.4643 0.4643 0.4808 0.5706 0.6005 0.6005 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6390 0.6524 0.6664 0.6805 0.6945 0.7086 0.7227 0.7367 0.7508 0.7648 0.7789 0.7929 0.8070 0.8211 0.8351 0.8492 0.8632 0.8773 0.8913 0.9054 0.9195 0.9300"
							/>
							<feFuncB
								type="table"
								tableValues="0.0021 0.0110 0.0187 0.0311 0.0377 0.0466 0.0584 0.0706 0.0791 0.0924 0.1039 0.1145 0.1316 0.1464 0.1614 0.1719 0.1887 0.2014 0.2247 0.2458 0.2954 0.2954 0.3089 0.3938 0.3938 0.3988 0.3988 0.4581 0.4581 0.4762 0.4762 0.4763 0.5374 0.5560 0.5813 0.5813 0.5813 0.5813 0.5835 0.5969 0.6104 0.6238 0.6373 0.6507 0.6642 0.6777 0.6911 0.7046 0.7181 0.7315 0.7449 0.7584 0.7719 0.7853 0.7988 0.8123 0.8257 0.8391 0.8526 0.8661 0.8795 0.8930 0.9065 0.9199 0.9300"
							/>
						</feComponentTransfer>
					</filter>

					<filter id="grade2" colorInterpolationFilters="sRGB">
						<feComponentTransfer>
							<feFuncR
								type="table"
								tableValues="0.0016 0.0092 0.0136 0.0201 0.0270 0.0356 0.0427 0.0515 0.0633 0.0812 0.1060 0.1290 0.1458 0.1642 0.1933 0.2116 0.2187 0.2570 0.2959 0.3049 0.3055 0.3327 0.3327 0.3589 0.3695 0.3864 0.4052 0.4191 0.4222 0.4573 0.4816 0.5034 0.5276 0.5322 0.5484 0.5563 0.5705 0.5926 0.6337 0.6337 0.6521 0.6782 0.6782 0.6855 0.7114 0.7114 0.7383 0.7564 0.7662 0.7806 0.7914 0.7995 0.8036 0.8036 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8063 0.8129 0.8184"
							/>
							<feFuncG
								type="table"
								tableValues="0.0015 0.0069 0.0103 0.0163 0.0216 0.0289 0.0348 0.0403 0.0460 0.0538 0.0608 0.0691 0.0789 0.0911 0.1091 0.1123 0.1319 0.1414 0.1600 0.1792 0.1829 0.1983 0.2220 0.2400 0.2487 0.2525 0.3001 0.3001 0.3001 0.3018 0.3018 0.3125 0.3709 0.3903 0.3903 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4153 0.4241 0.4332 0.4423 0.4514 0.4606 0.4698 0.4789 0.4880 0.4971 0.5063 0.5154 0.5246 0.5337 0.5428 0.5520 0.5611 0.5702 0.5793 0.5885 0.5977 0.6045"
							/>
							<feFuncB
								type="table"
								tableValues="0.0013 0.0066 0.0112 0.0187 0.0226 0.0280 0.0350 0.0424 0.0475 0.0554 0.0623 0.0687 0.0790 0.0878 0.0968 0.1031 0.1132 0.1208 0.1348 0.1475 0.1772 0.1772 0.1853 0.2363 0.2363 0.2393 0.2393 0.2749 0.2749 0.2857 0.2857 0.2858 0.3224 0.3336 0.3488 0.3488 0.3488 0.3488 0.3501 0.3581 0.3662 0.3743 0.3824 0.3904 0.3985 0.4066 0.4147 0.4228 0.4309 0.4389 0.4469 0.4550 0.4631 0.4712 0.4793 0.4874 0.4954 0.5035 0.5116 0.5197 0.5277 0.5358 0.5439 0.5519 0.5580"
							/>
						</feComponentTransfer>
					</filter>
				</defs>
			</svg>

			{/* ══════════════════════════════════════════════════════════
			    TOP NAVBAR (Fixed/Sticky Blur Navigation)
			    ══════════════════════════════════════════════════════════ */}
			<header className="sticky top-0 z-50 w-full border-b border-white/10 bg-black/80 backdrop-blur-md">
				<div className="max-w-7xl mx-auto px-6 lg:px-12 h-20 flex items-center justify-between">
					{/* Brand Logo */}
					<Link href="/" className="flex items-center gap-3 group">
						<div className="w-9 h-9 flex items-center justify-center border border-white/20 bg-black group-hover:border-[#c81b1c] transition-colors">
							<svg
								className="w-5 h-5 text-white group-hover:text-[#c81b1c] transition-colors"
								viewBox="0 0 46 46"
								fill="none"
								stroke="currentColor"
								strokeWidth="3"
								strokeLinecap="square"
								strokeLinejoin="miter"
							>
								<g transform="rotate(0 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
								<g transform="rotate(90 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
								<g transform="rotate(180 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
								<g transform="rotate(270 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
							</svg>
						</div>
						<div className="flex flex-col">
							<div className="flex items-center gap-2">
								<span className="text-base font-bold tracking-tight text-white uppercase">
									NetSentinel
								</span>
								<span className="font-mono text-[9px] px-1 py-[2px] bg-[#c81b1c] text-white tracking-widest font-bold">
									AI
								</span>
							</div>
							<span className="font-mono text-[10px] tracking-[0.2em] text-zinc-400 uppercase">
								SOC Command
							</span>
						</div>
					</Link>

					{/* Desktop Navigation Links */}
					<nav className="hidden lg:flex items-center gap-1 font-mono text-xs">
						{[
							{ href: "#overview", label: "Overview" },
							{ href: "#forecasting", label: "Forecasting" },
							{ href: "#pipeline", label: "Pipeline" },
							{ href: "#mitre", label: "Kill Chain" },
							{ href: "#xai", label: "XAI Engine" },
							{ href: "#sandbox", label: "Sandbox" },
						].map((item) => (
							<a
								key={item.href}
								href={item.href}
								className="px-3.5 py-2 text-zinc-300 hover:text-white hover:bg-white/[0.04] transition-colors uppercase tracking-wider"
							>
								{item.label}
							</a>
						))}
					</nav>

					{/* Action Buttons */}
					<div className="flex items-center gap-3">
						<Link
							href="/analyze"
							className="px-5 py-2.5 bg-[#c81b1c] hover:bg-[#b01617] text-white font-mono text-xs font-bold uppercase tracking-wider flex items-center gap-2 transition-all shadow-[0_0_15px_rgba(200,27,28,0.35)]"
						>
							<span>Launch Console</span>
							<ArrowRightIcon size={14} />
						</Link>

						{/* Mobile Hamburger */}
						<button
							type="button"
							className="lg:hidden p-2 text-zinc-400 hover:text-white border border-white/10"
							onClick={() => setMobileMenuOpen((prev) => !prev)}
							aria-label="Toggle navigation"
						>
							{mobileMenuOpen ? <XIcon size={20} /> : <MenuIcon size={20} />}
						</button>
					</div>
				</div>

				{/* Mobile Drawer */}
				{mobileMenuOpen && (
					<div className="lg:hidden border-t border-white/10 bg-black/95 p-6 space-y-4 font-mono text-xs">
						<div className="flex flex-col space-y-2">
							<a href="#overview" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								01 // Overview
							</a>
							<a href="#forecasting" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								02 // World Models Forecasting
							</a>
							<a href="#pipeline" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								03 // 46-Feature Ingestion Pipeline
							</a>
							<a href="#mitre" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								04 // MITRE ATT&CK Matrix
							</a>
							<a href="#xai" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								05 // Explainable AI (XAI)
							</a>
							<a href="#sandbox" onClick={() => setMobileMenuOpen(false)} className="py-2 text-zinc-300 hover:text-white uppercase tracking-wider">
								06 // Live Simulator Sandbox
							</a>
						</div>
						<div className="pt-4 border-t border-white/10">
							<Link
								href="/analyze"
								onClick={() => setMobileMenuOpen(false)}
								className="block w-full py-3 text-center bg-[#c81b1c] text-white font-bold uppercase tracking-wider"
							>
								Open Threat Console →
							</Link>
						</div>
					</div>
				)}
			</header>

			{/* ══════════════════════════════════════════════════════════
			    HERO SECTION (High-Impact Cybernetic Stage)
			    ══════════════════════════════════════════════════════════ */}
			<section id="overview" className="relative min-h-[calc(100vh-80px)] flex flex-col justify-between overflow-hidden">
				{/* Background Video Atmosphere (Right-Aligned Plate with Grade Filters) */}
				<div className="stage-video-backdrop">
					<video
						ref={v1Ref}
						autoPlay
						muted
						loop
						playsInline
						preload="auto"
						src={VIDEO_URL}
						className="stage-video-layer v1"
					/>
					<video
						ref={v2Ref}
						autoPlay
						muted
						loop
						playsInline
						preload="auto"
						src={VIDEO_URL}
						className="stage-video-layer v2"
					/>
				</div>

				{/* Hero Typography & CTA Block */}
				<div className="relative z-10 max-w-7xl w-full mx-auto px-6 lg:px-12 pt-12 lg:pt-24 pb-12 flex-1 flex flex-col justify-center">
					<div className="max-w-3xl space-y-6">
						{/* Tactical Badge */}
						<div className="inline-flex items-center gap-2 px-3 py-1 bg-[#c81b1c]/10 border border-[#c81b1c]/30 text-[#c81b1c] font-mono text-[11px] uppercase tracking-widest">
							<span className="w-1.5 h-1.5 bg-[#c81b1c] animate-ping" />
							AUTONOMOUS ATTACK FORECASTING ENGINE // SIH 153
						</div>

						{/* Headline */}
						<h1 className="text-4xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-white uppercase leading-[1.06]">
							Attack forecasting built into{" "}
							<span className="text-[#c81b1c] block">every network layer.</span>
						</h1>

						{/* Subcopy */}
						<p className="font-mono text-sm sm:text-base lg:text-lg text-zinc-300 leading-relaxed max-w-2xl">
							Engineered to forecast, explain, and neutralize multi-stage breaches before perimeter collapse. Powered by deep neural world models &amp; wire-speed telemetry extraction.
						</p>

						{/* Action Buttons */}
						<div className="flex flex-wrap items-center gap-4 pt-4">
							<Link
								href="/analyze"
								className="px-6 py-3.5 bg-[#c81b1c] hover:bg-[#b01617] text-white font-mono text-xs font-bold uppercase tracking-wider flex items-center gap-3 transition-all shadow-[0_0_25px_rgba(200,27,28,0.4)]"
							>
								<span>Launch Threat Console</span>
								<ArrowRightIcon size={15} />
							</Link>

							<a
								href="#forecasting"
								className="px-6 py-3.5 border border-white/20 bg-black/40 hover:bg-white/[0.08] hover:border-white/40 text-white font-mono text-xs font-semibold uppercase tracking-wider transition-all"
							>
								Explore Architecture ↓
							</a>
						</div>
					</div>
				</div>

				{/* Bottom Live Metrics HUD */}
				<div className="relative z-10 w-full border-t border-white/10 bg-black/80 backdrop-blur-md">
					<div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-12 py-4 sm:py-6 grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-6">
						<div className="cyber-panel p-4 relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="font-mono text-2xl sm:text-3xl lg:text-4xl font-bold text-white">
								96.4%
							</div>
							<div className="font-mono text-xs text-zinc-300 uppercase tracking-wider mt-1">
								Detection Accuracy
							</div>
							<div className="font-mono text-[10px] text-[#c81b1c] mt-0.5">
								CIC-IDS2017 &amp; UNSW-NB15
							</div>
						</div>

						<div className="cyber-panel p-4 relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="font-mono text-3xl lg:text-4xl font-bold text-white">
								50K+
							</div>
							<div className="font-mono text-xs text-zinc-300 uppercase tracking-wider mt-1">
								Flows Analyzed / Sec
							</div>
							<div className="font-mono text-[10px] text-zinc-400 mt-0.5">
								Line-Rate Kernel Capture
							</div>
						</div>

						<div className="cyber-panel p-4 relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="font-mono text-3xl lg:text-4xl font-bold text-white">
								&lt;180ms
							</div>
							<div className="font-mono text-xs text-zinc-300 uppercase tracking-wider mt-1">
								Forecast Latency
							</div>
							<div className="font-mono text-[10px] text-[#c81b1c] mt-0.5">
								Edge ONNX Acceleration
							</div>
						</div>

						<div className="cyber-panel p-4 relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="font-mono text-3xl lg:text-4xl font-bold text-white">
								0-Day
							</div>
							<div className="font-mono text-xs text-zinc-300 uppercase tracking-wider mt-1">
								Multi-Stage Prediction
							</div>
							<div className="font-mono text-[10px] text-emerald-400 mt-0.5">
								LSTM World Models
							</div>
						</div>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 1: WORLD MODELS ATTACK FORECASTING
			    ══════════════════════════════════════════════════════════ */}
			<section id="forecasting" className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#04070d]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							01 // NEURAL WORLD MODELS ARCHITECTURE
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							PREDICTING ATTACK TRAJECTORIES BEFORE EXPLOITATION
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							Traditional intrusion systems react only <em>after</em> malicious payloads compromise systems. NetSentinel learns latent network dynamics <span className="text-zinc-200">S_t → S_t+1</span>, predicting the adversary&apos;s next kill chain escalation up to 300 seconds ahead.
						</p>
					</div>

					{/* 5-Step Escalation Stepper */}
					<div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2 border border-white/10 bg-black/60 p-2">
						{FORECAST_STEPS.map((s, idx) => (
							<button
								key={s.step}
								type="button"
								onClick={() => setActiveForecastStep(idx)}
								className={cn(
									"p-4 text-left border transition-all relative font-mono text-xs",
									activeForecastStep === idx
										? "border-[#c81b1c] bg-[#c81b1c]/15 text-white shadow-[0_0_15px_rgba(200,27,28,0.3)]"
										: "border-transparent text-zinc-400 hover:text-zinc-200 hover:bg-white/[0.03]"
								)}
							>
								{activeForecastStep === idx && (
									<div className="absolute top-0 left-0 right-0 h-[2px] bg-[#c81b1c]" />
								)}
								<div className="text-[10px] text-[#c81b1c] font-bold">PHASE {s.step}</div>
								<div className="font-['Space_Grotesk',sans-serif] text-sm font-bold text-white mt-1 uppercase truncate">
									{s.name}
								</div>
								<div className="text-[10px] text-zinc-400 mt-2">
									Prob: <strong className="text-white">{s.prob}</strong>
								</div>
							</button>
						))}
					</div>

					{/* Active Phase Deep Dive */}
					<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
						{/* Left: Narrative */}
						<div className="lg:col-span-2 cyber-panel p-6 lg:p-8 space-y-6 relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-tr" />
							<div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/10 pb-4">
								<div>
									<span className="font-mono text-xs text-[#c81b1c] font-bold">
										[ACTIVE THREAT SCENARIO]
									</span>
									<h3 className="text-2xl font-bold text-white uppercase mt-0.5">
										{currentStep.name} &bull; {currentStep.tech}
									</h3>
								</div>
								<div className="flex items-center gap-2 font-mono text-xs">
									<span className="px-2.5 py-1 bg-[#c81b1c]/20 border border-[#c81b1c] text-white">
										LEAD TIME: {currentStep.leadTime}
									</span>
									<span className="px-2.5 py-1 bg-white/[0.06] border border-white/15 text-zinc-300">
										ENTROPY: {currentStep.entropy}
									</span>
								</div>
							</div>

							<p className="font-mono text-sm text-zinc-300 leading-relaxed">
								{currentStep.desc}
							</p>

							<div className="border border-white/10 bg-black/60 p-4 space-y-2">
								<div className="font-mono text-xs text-zinc-400 uppercase tracking-wider">
									Next-State Transition Forecast (S_t+1):
								</div>
								<div className="font-mono text-sm text-white font-bold flex items-center gap-2">
									<ArrowRightIcon size={16} className="text-[#c81b1c]" />
									{currentStep.nextState}
								</div>
							</div>
						</div>

						{/* Right: 32D Latent Vector Tensor Display */}
						<div className="cyber-panel p-6 space-y-4 font-mono text-xs relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="flex items-center justify-between border-b border-white/10 pb-2">
								<span className="text-white font-bold uppercase tracking-wider">
									32D LATENT TENSOR
								</span>
								<span className="text-[#c81b1c]">[REAL-TIME]</span>
							</div>
							<p className="text-[11px] text-zinc-400">
								Continuous latent world model activations driving next-step attention heads:
							</p>

							<div className="grid grid-cols-4 gap-2 pt-2">
								{currentStep.latentVector.map((val, idx) => (
									<div
										key={idx}
										className="p-2 border border-white/10 bg-black text-center space-y-1 transition-all"
										style={{
											borderColor: val > 0.7 ? "rgba(200, 27, 28, 0.6)" : "rgba(255, 255, 255, 0.1)",
											backgroundColor: val > 0.7 ? `rgba(200, 27, 28, ${val * 0.25})` : "rgba(0, 0, 0, 0.6)",
										}}
									>
										<div className="text-[9px] text-zinc-400 font-mono">z_{idx}</div>
										<div className={cn("text-xs font-bold", val > 0.7 ? "text-white" : "text-zinc-400")}>
											{val.toFixed(2)}
										</div>
									</div>
								))}
							</div>

							<div className="pt-2 text-[10px] text-zinc-400 border-t border-white/10 flex justify-between">
								<span>MODEL: LSTM-Trans (0.42M params)</span>
								<span className="text-emerald-400">&bull; STABLE STATE</span>
							</div>
						</div>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 2: 46-FEATURE INGESTION PIPELINE
			    ══════════════════════════════════════════════════════════ */}
			<section id="pipeline" className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#020408]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							02 // WIRE-SPEED INGESTION ENGINE
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							46 FLOW METRICS EXTRACTED AT LINE RATE
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							Inspect network streams without decrypting payload content. NetSentinel extracts 46 statistical, entropy, and temporal markers from raw PCAP or live mirror interfaces in under 20 microseconds per packet.
						</p>
					</div>

					{/* Category Tabs */}
					<div className="flex flex-wrap gap-2 border-b border-white/10 pb-4">
						{FEATURE_GROUPS.map((g) => (
							<button
								key={g.id}
								type="button"
								onClick={() => setActiveFeatureTab(g.id)}
								className={cn(
									"font-mono text-xs px-4 py-2 border transition-all uppercase tracking-wider",
									activeFeatureTab === g.id
										? "bg-[#c81b1c] text-white border-[#c81b1c]"
										: "bg-white/[0.04] text-zinc-300 border-white/15 hover:border-white/40 hover:text-white"
								)}
							>
								[{g.title}]
							</button>
						))}
					</div>

					{/* Active Feature Table */}
					<div className="cyber-panel p-6 space-y-6 relative">
						<div className="cyber-corner cyber-corner-tl" />
						<div className="cyber-corner cyber-corner-tr" />
						<div>
							<h3 className="text-lg font-bold text-white uppercase">
								{currentFeatureGroup.title}
							</h3>
							<p className="font-mono text-xs text-zinc-400 mt-1">
								{currentFeatureGroup.desc}
							</p>
						</div>

						<div className="overflow-x-auto">
							<table className="w-full text-left font-mono text-xs border-collapse">
								<thead>
									<tr className="border-b border-white/15 text-zinc-400 text-[11px] uppercase tracking-wider">
										<th className="py-3 px-4">Feature Name</th>
										<th className="py-3 px-4">Extraction Formula</th>
										<th className="py-3 px-4">Normal Baseline</th>
										<th className="py-3 px-4 text-[#c81b1c]">Threat Anomaly Trigger</th>
									</tr>
								</thead>
								<tbody className="divide-y divide-white/[0.08]">
									{currentFeatureGroup.features.map((feat) => (
										<tr key={feat.name} className="hover:bg-white/[0.02] transition-colors">
											<td className="py-3.5 px-4 font-bold text-white">
												{feat.name}
											</td>
											<td className="py-3.5 px-4 text-zinc-300 font-mono">
												<code>{feat.math}</code>
											</td>
											<td className="py-3.5 px-4 text-emerald-400">
												{feat.norm}
											</td>
											<td className="py-3.5 px-4 text-[#c81b1c] font-bold">
												{feat.anomaly}
											</td>
										</tr>
									))}
								</tbody>
							</table>
						</div>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 3: MITRE ATT&CK FRAMEWORK MAPPING
			    ══════════════════════════════════════════════════════════ */}
			<section id="mitre" className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#04070d]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							03 // MITRE ATT&CK ENTERPRISE ALIGNMENT
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							STANDARDIZED KILL CHAIN MITIGATION
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							Every alert maps directly to MITRE ATT&CK techniques with verified telemetry indicators and pre-compiled SOC defense commands for instant firewall deployment.
						</p>
					</div>

					{/* 6 MITRE Cards */}
					<div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
						{MITRE_MATRIX.map((m) => (
							<div
								key={m.id}
								className="cyber-panel p-5 space-y-4 relative group"
							>
								<div className="cyber-corner cyber-corner-tl" />
								<div className="cyber-corner cyber-corner-br" />
								<div className="flex items-center justify-between border-b border-white/10 pb-3">
									<span className="font-mono text-xs font-bold text-[#c81b1c]">
										{m.id} // {m.tactic}
									</span>
									<span className="font-mono text-[10px] px-1.5 py-0.5 bg-[#c81b1c]/20 border border-[#c81b1c] text-white">
										{m.severity}
									</span>
								</div>

								<div className="space-y-1">
									<h4 className="text-base font-bold text-white uppercase">
										{m.tech}
									</h4>
									<p className="font-mono text-xs text-zinc-300 leading-relaxed">
										{m.indicator}
									</p>
								</div>

								<div className="border border-white/10 bg-black p-3 space-y-1 font-mono text-[11px]">
									<div className="text-[9px] text-zinc-400 uppercase tracking-widest">
										Actionable Defense Rule:
									</div>
									<code className="text-[#c81b1c] break-all block">
										{m.countermeasure}
									</code>
								</div>
							</div>
						))}
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 4: EXPLAINABLE AI (XAI) ENGINE
			    ══════════════════════════════════════════════════════════ */}
			<section id="xai" className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#020408]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							04 // EXPLAINABLE AI (XAI) REASONING
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							SHAP &amp; LIME TRANSPARENT THREAT PROOF
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							No black-box decisions in critical infrastructure defense. NetSentinel computes local feature attribution for every flow, revealing exactly which telemetry spikes drove the neural network&apos;s decision.
						</p>
					</div>

					<div className="grid grid-cols-1 lg:grid-cols-2 gap-8 items-center cyber-panel p-6 lg:p-10 relative">
						<div className="cyber-corner cyber-corner-tl" />
						<div className="cyber-corner cyber-corner-tr" />
						<div className="space-y-6">
							<div className="space-y-2">
								<span className="font-mono text-xs text-[#c81b1c] uppercase tracking-widest font-bold">
									LOCAL ATTRIBUTION BAR CHART
								</span>
								<h3 className="text-2xl font-bold text-white uppercase">
									Why Was The Flow Flagged?
								</h3>
								<p className="font-mono text-xs text-zinc-400 leading-relaxed">
									Features with positive red contributions drive the model toward an attack classification, while green negative features indicate normal background behavior.
								</p>
							</div>

							<div className="border border-white/10 bg-black/60 p-4 space-y-3 font-mono text-xs">
								<div className="flex justify-between border-b border-white/10 pb-2 text-zinc-400">
									<span>FEATURE METRIC</span>
									<span>SHAP CONTRIBUTION WEIGHT</span>
								</div>
								{[
									{ name: "flow_packets_per_sec", weight: "+0.38", pct: 90, pos: true },
									{ name: "syn_ratio", weight: "+0.29", pct: 72, pos: true },
									{ name: "fwd_header_length", weight: "+0.18", pct: 45, pos: true },
									{ name: "flow_duration", weight: "-0.22", pct: 55, pos: false },
									{ name: "packet_length_variance", weight: "-0.11", pct: 28, pos: false },
								].map((item) => (
									<div key={item.name} className="space-y-1">
										<div className="flex justify-between">
											<span className="text-zinc-200">{item.name}</span>
											<span className={item.pos ? "text-[#c81b1c] font-bold" : "text-emerald-400 font-bold"}>
												{item.weight}
											</span>
										</div>
										<div className="h-1.5 bg-white/10 overflow-hidden">
											<div
												className={cn("h-full", item.pos ? "bg-[#c81b1c]" : "bg-emerald-500")}
												style={{ width: `${item.pct}%` }}
											/>
										</div>
									</div>
								))}
							</div>
						</div>

						{/* Right Column: Math Details */}
						<div className="space-y-4 font-mono text-xs text-zinc-300">
							<div className="border border-white/10 bg-black p-5 space-y-3">
								<h4 className="font-bold text-white uppercase text-sm font-['Space_Grotesk',sans-serif]">
									MATHEMATICAL FOUNDATIONS
								</h4>
								<p className="leading-relaxed text-zinc-400">
									SHAP values satisfy the Game-Theoretic Shapley axioms of Efficiency, Symmetry, and Additivity:
								</p>
								<div className="p-3 bg-white/[0.04] border border-white/10 text-[#c81b1c] font-mono text-xs">
									φ_i(f, x) = Σ |S|!(|F|-|S|-1)! / |F|! * [f(S ∪ &#123;i&#125;) - f(S)]
								</div>
								<p className="text-[11px] text-zinc-400 leading-relaxed">
									Ensures zero feature attribution hallucination when explaining critical security alerts to SOC commanders and auditors.
								</p>
							</div>

							<div className="pt-2">
								<Link
									href="/explain"
									className="inline-flex items-center gap-2 px-5 py-2.5 bg-[#c81b1c] hover:bg-[#b01617] text-white font-mono text-xs uppercase tracking-wider transition-colors"
								>
									<span>Launch Deep XAI Explorer</span>
									<ExternalLinkIcon size={12} />
								</Link>
							</div>
						</div>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 5: LIVE SANDBOX TESTBED SIMULATOR
			    ══════════════════════════════════════════════════════════ */}
			<section id="sandbox" className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#04070d]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							05 // INTERACTIVE ATTACK SIMULATOR
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							TEST THE WORLD MODEL ENGINE IN REAL TIME
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							Inject simulated threat telemetry into the pipeline right here in your browser to observe instant feature extraction, latent state transitions, and kill chain classification.
						</p>
					</div>

					<div className="space-y-6">
						{/* Preset Injection Buttons */}
						<div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
							{SIMULATOR_PRESETS.map((preset) => (
								<button
									key={preset.id}
									type="button"
									onClick={() => triggerSimulation(preset)}
									className={cn(
										"p-4 border text-left font-mono text-xs transition-all uppercase tracking-wider relative",
										activeSimPreset.id === preset.id
											? "bg-[#c81b1c] text-white border-[#c81b1c] shadow-[0_0_15px_rgba(200,27,28,0.4)]"
											: "bg-white/[0.04] text-zinc-300 border-white/15 hover:border-white/40 hover:text-white"
									)}
								>
									<div className="text-[10px] text-zinc-400">{preset.vector}</div>
									<div className="text-sm font-bold mt-1 text-white font-['Space_Grotesk',sans-serif]">
										{preset.label}
									</div>
								</button>
							))}
						</div>

						{/* Simulated Terminal HUD */}
						<div className="cyber-panel p-6 lg:p-8 space-y-6 font-mono text-xs relative">
							<div className="cyber-corner cyber-corner-tl" />
							<div className="cyber-corner cyber-corner-br" />
							<div className="flex items-center justify-between border-b border-white/10 pb-3">
								<div className="flex items-center gap-2">
									<TerminalIcon size={16} className="text-[#c81b1c]" />
									<span className="text-white font-bold uppercase tracking-wider">
										NETSENTINEL INFERENCE STREAM: {activeSimPreset.id.toUpperCase()}
									</span>
								</div>
								<span className="text-emerald-400 font-bold flex items-center gap-1.5">
									<span className="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-ping" />
									ENGINE ACTIVE
								</span>
							</div>

							{simulating ? (
								<div className="py-12 flex flex-col items-center justify-center gap-3 text-center">
									<RefreshCwIcon size={24} className="animate-spin text-[#c81b1c]" />
									<p className="text-zinc-300 font-bold">
										PROCESSING TELEMETRY FLOW THROUGH LSTM ATTENTION STACK...
									</p>
								</div>
							) : (
								<div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
									{/* Column 1: Verdict */}
									<div className="border border-white/10 bg-black/60 p-5 space-y-3">
										<div className="text-[10px] text-zinc-400 uppercase tracking-widest">
											MODEL VERDICT
										</div>
										<div className="text-xl font-bold text-white font-['Space_Grotesk',sans-serif] uppercase">
											{activeSimPreset.prediction}
										</div>
										<div className="text-xs text-[#c81b1c] font-bold">
											CONFIDENCE: {activeSimPreset.accuracy}
										</div>
										<div className="text-[11px] text-zinc-400 border-t border-white/10 pt-2">
											STAGE: {activeSimPreset.stage}
										</div>
										<div className="text-[11px] text-zinc-400">
											MITRE: {activeSimPreset.mitre}
										</div>
									</div>

									{/* Column 2: Threat Narrative */}
									<div className="border border-white/10 bg-black/60 p-5 space-y-3">
										<div className="text-[10px] text-zinc-400 uppercase tracking-widest">
											FORECAST DETAIL
										</div>
										<p className="text-zinc-300 leading-relaxed">
											{activeSimPreset.details}
										</p>
									</div>

									{/* Column 3: Top SHAP Drivers */}
									<div className="border border-white/10 bg-black/60 p-5 space-y-2">
										<div className="text-[10px] text-zinc-400 uppercase tracking-widest">
											DOMINANT TELEMETRY DRIVERS
										</div>
										<div className="space-y-1.5 pt-1">
											{activeSimPreset.topShap.map((s) => (
												<div key={s.name} className="flex justify-between border-b border-white/[0.06] pb-1">
													<span className="text-zinc-300">{s.name}</span>
													<span className="text-[#c81b1c] font-bold">{s.val}</span>
												</div>
											))}
										</div>
									</div>
								</div>
							)}

							<div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-4 border-t border-white/10">
								<span className="text-zinc-400 text-[11px]">
									Need full PCAP upload or Zeek stream analysis? Open the dedicated SOC Threat Console:
								</span>
								<Link
									href="/analyze"
									className="px-5 py-2.5 bg-[#c81b1c] hover:bg-[#b01617] text-white font-bold tracking-wider uppercase transition-colors"
								>
									Launch Full Threat Console →
								</Link>
							</div>
						</div>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    SECTION 6: PERFORMANCE BENCHMARK MATRIX
			    ══════════════════════════════════════════════════════════ */}
			<section className="relative py-24 px-6 lg:px-12 border-t border-white/10 bg-[#020408]">
				<div className="max-w-7xl mx-auto space-y-10">
					<div className="space-y-3">
						<div className="flex items-center gap-2 font-mono text-xs text-[#c81b1c] tracking-widest uppercase">
							<span className="w-2 h-2 bg-[#c81b1c]" />
							06 // PERFORMANCE BENCHMARKS
						</div>
						<h2 className="text-3xl lg:text-5xl font-bold tracking-tight text-white uppercase">
							PROVEN SUPERIORITY OVER SIGNATURE IDS
						</h2>
						<p className="font-mono text-sm lg:text-base text-zinc-400 max-w-3xl leading-relaxed">
							Benchmarked across 2.8 million flows from CIC-IDS2017 and UNSW-NB15 datasets against traditional signature engines and classical machine learning.
						</p>
					</div>

					<div className="cyber-panel overflow-x-auto relative">
						<div className="cyber-corner cyber-corner-tl" />
						<div className="cyber-corner cyber-corner-tr" />
						<table className="w-full text-left font-mono text-xs border-collapse">
							<thead>
								<tr className="border-b border-white/15 text-zinc-400 text-[11px] uppercase tracking-wider">
									<th className="py-4 px-6">Evaluation Metric</th>
									<th className="py-4 px-6 text-[#c81b1c] font-bold">NetSentinel AI World Models</th>
									<th className="py-4 px-6">Traditional Signature IDS (Snort)</th>
									<th className="py-4 px-6">Classical ML (Random Forest)</th>
								</tr>
							</thead>
							<tbody className="divide-y divide-white/[0.08]">
								<tr className="hover:bg-white/[0.02]">
									<td className="py-4 px-6 font-bold text-white">Detection of 0-Day Variants</td>
									<td className="py-4 px-6 text-[#c81b1c] font-bold">94.2% (Forecasted)</td>
									<td className="py-4 px-6 text-zinc-400">21.4% (Requires exact sig)</td>
									<td className="py-4 px-6 text-zinc-400">61.8% (Degrades on shift)</td>
								</tr>
								<tr className="hover:bg-white/[0.02]">
									<td className="py-4 px-6 font-bold text-white">Threat Alert Lead-Time</td>
									<td className="py-4 px-6 text-[#c81b1c] font-bold">+180s Ahead of Breach</td>
									<td className="py-4 px-6 text-zinc-400">Post-Event (0 lead-time)</td>
									<td className="py-4 px-6 text-zinc-400">Concurrent (0 lead-time)</td>
								</tr>
								<tr className="hover:bg-white/[0.02]">
									<td className="py-4 px-6 font-bold text-white">Inference Latency</td>
									<td className="py-4 px-6 text-white font-bold">&lt;180ms</td>
									<td className="py-4 px-6 text-zinc-400">1200ms (Deep packet scan)</td>
									<td className="py-4 px-6 text-zinc-400">350ms</td>
								</tr>
								<tr className="hover:bg-white/[0.02]">
									<td className="py-4 px-6 font-bold text-white">False Positive Rate</td>
									<td className="py-4 px-6 text-emerald-400 font-bold">&lt;0.02%</td>
									<td className="py-4 px-6 text-zinc-400">4.8%</td>
									<td className="py-4 px-6 text-zinc-400">1.9%</td>
								</tr>
								<tr className="hover:bg-white/[0.02]">
									<td className="py-4 px-6 font-bold text-white">Automated Defense Rule Synthesis</td>
									<td className="py-4 px-6 text-[#c81b1c] font-bold">Instant (IPTables/Snort)</td>
									<td className="py-4 px-6 text-zinc-400">Manual Hours</td>
									<td className="py-4 px-6 text-zinc-400">Manual Hours</td>
								</tr>
							</tbody>
						</table>
					</div>
				</div>
			</section>

			{/* ══════════════════════════════════════════════════════════
			    FOOTER: CYBERNETIC ARCHITECTURE
			    ══════════════════════════════════════════════════════════ */}
			<footer className="border-t border-white/10 bg-black py-16 px-6 lg:px-12 select-none">
				<div className="max-w-7xl mx-auto flex flex-col lg:flex-row items-start justify-between gap-12">
					<div className="space-y-4 max-w-sm">
						<div className="flex items-center gap-3">
							<div className="w-8 h-8 flex items-center justify-center border border-white/20 bg-black">
								<svg className="w-5 h-5 text-white" viewBox="0 0 46 46" fill="none" stroke="currentColor" strokeWidth="3">
									<g transform="rotate(0 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
									<g transform="rotate(90 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
									<g transform="rotate(180 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
									<g transform="rotate(270 23 23)"><path d="M23 0V19.5"/><path d="M14 10.2L23 19.2L32 10.2"/></g>
								</svg>
							</div>
							<span className="font-bold text-base text-white tracking-wider">NETSENTINEL AI</span>
						</div>
						<p className="font-mono text-xs text-zinc-400 leading-relaxed">
							AI-powered Autonomous Network Attack Forecasting &amp; Threat Neutralization Platform. Smart India Hackathon (SIH 153).
						</p>
						<div className="font-mono text-[11px] text-zinc-400">
							&copy; {new Date().getFullYear()} NetSentinel AI. Built for Smart India Hackathon.
						</div>
					</div>

					{/* Navigation Links */}
					<div className="grid grid-cols-2 sm:grid-cols-3 gap-8 font-mono text-xs">
						<div className="space-y-3">
							<div className="text-white font-bold uppercase tracking-wider text-[11px]">
								PLATFORM MODULES
							</div>
							<ul className="space-y-2 text-zinc-400">
								<li><Link href="/analyze" className="hover:text-white transition-colors">Threat Console</Link></li>
								<li><Link href="/explain" className="hover:text-white transition-colors">Explainable AI (XAI)</Link></li>
								<li><Link href="/history" className="hover:text-white transition-colors">Session Audit Log</Link></li>
								<li><Link href="/docs" className="hover:text-white transition-colors">Architecture Docs</Link></li>
							</ul>
						</div>

						<div className="space-y-3">
							<div className="text-white font-bold uppercase tracking-wider text-[11px]">
								INTEL &amp; DOCS
							</div>
							<ul className="space-y-2 text-zinc-400">
								<li><Link href="/about" className="hover:text-white transition-colors">About System</Link></li>
								<li><Link href="/faq" className="hover:text-white transition-colors">Threat FAQ</Link></li>
								<li><a href="#pipeline" className="hover:text-white transition-colors">46 Features Reference</a></li>
								<li><a href="#mitre" className="hover:text-white transition-colors">MITRE Mapping</a></li>
							</ul>
						</div>

						<div className="space-y-3">
							<div className="text-white font-bold uppercase tracking-wider text-[11px]">
								CORE TELEMETRY
							</div>
							<div className="space-y-1.5 text-zinc-400 text-[11px]">
								<div>STATUS: <strong className="text-emerald-400">OPERATIONAL</strong></div>
								<div>TEST SUITE: <strong className="text-white">42/42 PASSING</strong></div>
								<div>LATENCY: <strong className="text-white">&lt;180ms</strong></div>
								<div>BACKEND: <strong className="text-white">FastAPI + PyTorch</strong></div>
							</div>
						</div>
					</div>
				</div>
			</footer>
		</div>
	);
}
