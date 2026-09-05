#!/usr/bin/env python3
"""
NetSentinel AI - Premium Motion Video Renderer
Renders ~39s animated intro video with synthesized cyberpunk audio.
Deps: numpy, matplotlib, scipy, ffmpeg
Run: python video/render.py
Out: video/netsentinel_premium.mp4
"""

import os
import time
import wave
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import matplotlib.patheffects as pe

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRAMES_DIR = os.path.join(ROOT, "video", "frames")
AUDIO_DIR = os.path.join(ROOT, "video", "audio")
OUT_PATH = os.path.join(ROOT, "video", "netsentinel_premium.mp4")

W, H = 1920, 1080
DPI = 100
FSIZE = (W / DPI, H / DPI)
FPS = 30

BG = "#08090d"
CYAN = "#00f0ff"
RED = "#ff2244"
PURPLE = "#b347ea"
GREEN = "#00ff88"
AMBER = "#ffaa00"
WHITE = "#e8e8e8"
GRAY = "#3a3f55"

np.random.seed(42)

# ── Audio helpers ─────────────────────────────────────────────────────────────

def _note(freq, dur, sr=44100, amp=0.5, kind="sine"):
	t = np.linspace(0, dur, int(sr * dur), False)
	if kind == "sine":
		sig = np.sin(2 * np.pi * freq * t)
	elif kind == "square":
		sig = np.sign(np.sin(2 * np.pi * freq * t))
	elif kind == "saw":
		sig = 2 * (t * freq - np.floor(t * freq + 0.5))
	elif kind == "noise":
		sig = np.random.uniform(-1, 1, len(t))
	elif kind == "glitch":
		sig = np.sin(2 * np.pi * freq * t) * (1 + 0.5 * np.sin(2 * np.pi * 17 * t))
	else:
		sig = np.sin(2 * np.pi * freq * t)
	env = np.exp(-3.5 * t / dur)
	return (sig * env * amp).astype(np.float32)


def _sweep(f1, f2, dur, sr=44100, amp=0.4, kind="sine"):
	t = np.linspace(0, dur, int(sr * dur), False)
	phase = 2 * np.pi * (f1 * t + (f2 - f1) / (2 * dur) * t ** 2)
	if kind == "saw":
		sig = 2 * (t * (f1 + (f2 - f1) * t / dur) - np.floor(t * (f1 + (f2 - f1) * t / dur) + 0.5))
	else:
		sig = np.sin(phase)
	env = np.exp(-2 * t / dur)
	return (sig * env * amp).astype(np.float32)


def _chord(freqs, dur, kind="sine", amp=0.3):
	parts = [_note(f, dur, kind=kind, amp=amp / len(freqs)) for f in freqs]
	return np.sum(parts, axis=0)


def write_wav(path, sig, sr=44100):
	sig = np.clip(sig, -1, 1)
	data = (sig * 32767).astype(np.int16)
	with wave.open(path, "w") as w:
		w.setnchannels(1)
		w.setsampwidth(2)
		w.setframerate(sr)
		w.writeframes(data.tobytes())


def build_audio():
	print(" [audio] Synthesizing sound effects ...")
	clips = []
	# Scene 1: title - rising sweep + chord
	clips.append(_sweep(60, 440, 2.0, amp=0.35, kind="sine"))
	clips.append(_chord([220, 330, 440], 3.5, kind="sine", amp=0.15))
	# Scene 2: problem - glitch + noise
	clips.append(_note(80, 0.3, kind="glitch", amp=0.4))
	clips.append(np.zeros(int(44100 * 0.2)))
	clips.append(_note(60, 2.5, kind="noise", amp=0.15))
	clips.append(_chord([110, 165, 220], 2.5, kind="saw", amp=0.08))
	# Scene 3: pipeline - data beeps
	beeps = []
	for _ in range(10):
		beeps.append(_note(1200, 0.08, kind="sine", amp=0.2))
		beeps.append(np.zeros(int(44100 * 0.12)))
	clips.append(np.concatenate(beeps))
	clips.append(_chord([330, 440, 550], 3.0, kind="sine", amp=0.1))
	# Scene 4: models - electronic pulse
	clips.append(_sweep(100, 800, 1.0, amp=0.25, kind="saw"))
	clips.append(_note(200, 3.0, kind="sine", amp=0.12))
	# Scene 5: MITRE - rising alarm
	alarm = []
	for i in range(20):
		freq = 200 + i * 30
		alarm.append(_note(freq, 0.2, kind="square", amp=0.12))
	clips.append(np.concatenate(alarm))
	clips.append(_chord([110, 220, 330], 2.0, kind="sine", amp=0.08))
	# Scene 6: forecast - predictive tones
	pred = []
	for i in range(5):
		pred.append(_note(400 + i * 80, 0.5, kind="sine", amp=0.2))
		pred.append(np.zeros(int(44100 * 0.1)))
	clips.append(np.concatenate(pred))
	clips.append(_note(300, 3.0, kind="sine", amp=0.08))
	# Scene 7: dashboard - alert siren
	siren = []
	for i in range(60):
		freq = 400 + 200 * np.sin(i * 0.3)
		siren.append(_note(freq, 0.08, kind="square", amp=0.18))
	clips.append(np.concatenate(siren))
	clips.append(_chord([220, 330], 2.5, kind="sine", amp=0.06))
	# Scene 8: outro - dramatic finale
	clips.append(_sweep(80, 880, 1.5, amp=0.35, kind="saw"))
	clips.append(_chord([220, 330, 440, 550], 3.0, kind="sine", amp=0.2))
	clips.append(_note(880, 1.0, kind="sine", amp=0.25))

	combined = np.concatenate(clips).astype(np.float32)
	audio_path = os.path.join(AUDIO_DIR, "full.wav")
	write_wav(audio_path, combined)
	return audio_path

# ── Easing ────────────────────────────────────────────────────────────────────

def ease(t, kind="inout"):
	if kind == "in":
		return t * t
	if kind == "out":
		return 1 - (1 - t) ** 2
	if t < 0.5:
		return 2 * t * t
	return -1 + (4 - 2 * t) * t


def lerp(a, b, t):
	return a + (b - a) * t


def clamp(v, lo, hi):
	return max(lo, min(hi, v))

# ── FrameCtx ──────────────────────────────────────────────────────────────────

class FrameCtx:
	def __init__(self):
		self.fig, self.ax = plt.subplots(figsize=FSIZE, dpi=DPI)
		self.ax.set_facecolor(BG)
		self.ax.set_xlim(0, W)
		self.ax.set_ylim(0, H)
		self.ax.axis("off")
		self.fig.patch.set_facecolor(BG)
		self.elements = []
		self.particles = self._init_particles(70)

	def _init_particles(self, n):
		pts = []
		for _ in range(n):
			x = np.random.uniform(0, W)
			y = np.random.uniform(0, H)
			r = np.random.uniform(0.5, 2.5)
			c = np.random.choice([CYAN, PURPLE, GREEN, WHITE])
			h, = self.ax.plot(x, y, "o", color=c, ms=r * 3, alpha=0.15)
			pts.append((h, x, y, np.random.uniform(-0.3, 0.3), np.random.uniform(-0.3, 0.3)))
		return pts

	def _draw_particles(self, f):
		arts = []
		for (h, x, y, vx, vy) in self.particles:
			nx, ny = (x + vx) % W, (y + vy) % H
			h.set_data([nx], [ny])
			alpha = 0.05 + 0.12 * np.sin(f * 0.04 + x)
			h.set_alpha(max(0.01, min(1.0, alpha)))
			arts.append(h)
		return arts

	def text(self, x, y, content, size=20, color=WHITE, ha="center", va="center", glow=None, weight="normal", alpha=1, zorder=10):
		alpha = max(0.0, min(1.0, alpha))
		t = self.ax.text(x, y, content, ha=ha, va=va, fontsize=size, color=color, weight=weight, alpha=alpha, zorder=zorder)
		if glow:
			t.set_path_effects([pe.withStroke(linewidth=glow[0], foreground=glow[1])])
		self.elements.append(t)
		return t

	def rect(self, x, y, w, h_, fc, ec=None, alpha=1, zorder=5):
		alpha = max(0.0, min(1.0, alpha))
		r = mpatches.FancyBboxPatch((x, y), w, h_, boxstyle="round,pad=6",
			facecolor=fc, edgecolor=ec or GRAY, linewidth=1.5, alpha=alpha, zorder=zorder)
		self.ax.add_patch(r)
		self.elements.append(r)
		return r

	def line(self, x1, y1, x2, y2, color=CYAN, lw=1.5, alpha=1, zorder=4):
		alpha = max(0.0, min(1.0, alpha))
		l, = self.ax.plot([x1, x2], [y1, y2], color=color, lw=lw, alpha=alpha, zorder=zorder)
		self.elements.append(l)
		return l

	def circle(self, x, y, r, fc, ec=None, lw=2, alpha=1, zorder=6):
		alpha = max(0.0, min(1.0, alpha))
		c = mpatches.Circle((x, y), r, facecolor=fc, edgecolor=ec or CYAN, linewidth=lw, alpha=alpha, zorder=zorder)
		self.ax.add_patch(c)
		self.elements.append(c)
		return c

	def bar(self, x, y, w, h, fc, ec=None, alpha=1, zorder=4):
		alpha = max(0.0, min(1.0, alpha))
		b = plt.Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec or GRAY, linewidth=1, alpha=alpha, zorder=zorder)
		self.ax.add_patch(b)
		self.elements.append(b)
		return b

	def wedge(self, cx, cy, r, theta1, theta2, fc, ec=None, alpha=1):
		alpha = max(0.0, min(1.0, alpha))
		w = mpatches.Wedge((cx, cy), r, theta1, theta2, facecolor=fc, edgecolor=ec or GRAY, linewidth=1, alpha=alpha, zorder=2)
		self.ax.add_patch(w)
		self.elements.append(w)
		return w

	def clear(self):
		for e in self.elements:
			try:
				e.remove()
			except Exception:
				pass
		self.elements.clear()

	def save_frame(self, path):
		self.fig.savefig(path, dpi=DPI, facecolor=BG, edgecolor="none", bbox_inches=None, pad_inches=0)
		self.clear()

# ── Scenes ────────────────────────────────────────────────────────────────────

def scene_title(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	# Subtle grid
	for xi in range(0, int(W), 80):
		la = 0.04 + 0.03 * np.sin(f * 0.02 + xi * 0.01)
		ctx.line(xi, 0, xi, H, color=CYAN, lw=0.5, alpha=la)
	for yi in range(0, int(H), 80):
		la = 0.04 + 0.03 * np.sin(f * 0.02 + yi * 0.01)
		ctx.line(0, yi, W, yi, color=CYAN, lw=0.5, alpha=la)

	# Scan sweep
	scan_y = (t * H * 1.4) % (H + 200) - 100
	ctx.line(0, scan_y, W, scan_y, color=CYAN, lw=2, alpha=0.5)
	for i in range(5):
		ctx.line(0, scan_y - i * 12, W, scan_y - i * 12, color=CYAN, lw=1, alpha=0.12 * (1 - i / 5))

	# Shield
	shield_alpha = ease(clamp(t * 2, 0, 1), "inout")
	shield_r = 180 * shield_alpha
	shield = mpatches.Circle((cx, cy + 30), shield_r, facecolor="#0d1520",
		edgecolor=CYAN, linewidth=3, alpha=max(0, 0.8 * shield_alpha), zorder=3)
	ctx.ax.add_patch(shield)
	ctx.elements.append(shield)

	# Radar dot
	angle = (f / total) * 4 * np.pi
	rx = cx + shield_r * 0.85 * np.cos(angle)
	ry = cy + 30 + shield_r * 0.85 * np.sin(angle)
	if shield_r > 10:
		ctx.circle(rx, ry, 5, fc=CYAN, ec=CYAN, lw=0, alpha=0.8)

	# Title reveal
	title_t = ease(clamp((t - 0.1) / 0.4, 0, 1), "out")
	scale = 0.3 + 0.7 * ease(clamp((t - 0.1) / 0.5, 0, 1), "out")
	offset_y = 50 * (1 - ease(clamp((t - 0.1) / 0.5, 0, 1), "out"))

	ctx.text(cx, cy + 30 + offset_y, "NetSentinel", size=int(72 * scale),
		color=WHITE, glow=(4, CYAN), weight="bold")
	ctx.text(cx, cy - 40 + offset_y * 0.7, "AI", size=int(80 * scale),
		color=CYAN, glow=(5, CYAN), weight="bold")

	# Subtitle
	sub_t = ease(clamp((t - 0.4) / 0.3, 0, 1), "out")
	if sub_t > 0:
		ctx.text(cx, cy - 120, "Network Attack Forecasting", size=int(22 * sub_t), color=WHITE, alpha=sub_t * 0.9)
		ctx.text(cx, cy - 155, "World Models · K-Step Prediction · MITRE ATT&CK",
			size=int(14 * sub_t), color=CYAN, alpha=sub_t * 0.7)

	# SIH badge
	badge_t = ease(clamp((t - 0.6) / 0.3, 0, 1), "out")
	if badge_t > 0:
		ctx.rect(cx - 80, 80, 160, 36, fc="#1a0a0a", ec=RED, alpha=badge_t)
		ctx.text(cx, 98, "SIH 2026 | NTRO", size=12, color=RED, weight="bold", alpha=badge_t)

	ctx._draw_particles(f)


def scene_problem(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	# Binary rain
	cols = 20
	col_w = W / cols
	for c in range(cols):
		offset = ((f * 3 + c * 37) % 600) / 600
		y_base = (1 - offset) * H
		for row in range(8):
			by = y_base - row * 28
			if 0 < by < H:
				bits = "".join(np.random.choice(["0", "1"]) for _ in range(8))
				color = RED if np.random.rand() < 0.2 else GRAY
				alpha = max(0, 0.6 - row * 0.07)
				ctx.text(c * col_w + col_w / 2, by, bits, size=8, color=color, alpha=alpha)

	# Attack origins
	attack_nodes = [(300, 700), (700, 750), (1200, 720), (1600, 680)]
	alert_t = ease(clamp(t * 1.5, 0, 1), "inout")
	for i, (ax_, ay_) in enumerate(attack_nodes):
		pulse = 1 + 0.3 * np.sin(f * 0.15 + i)
		ctx.circle(ax_, ay_, 18 * pulse, fc=RED, ec=RED, lw=0, alpha=0.7 * alert_t)
		ctx.text(ax_, ay_, "!", size=18, color=WHITE, weight="bold", alpha=alert_t)

	# Lines to center
	for i, (ax_, ay_) in enumerate(attack_nodes):
		prog = ease(clamp((t - 0.2 - i * 0.05) / 0.5, 0, 1), "inout")
		if prog > 0:
			ex = lerp(ax_, cx, prog)
			ey = lerp(ay_, cy, prog)
			ctx.line(ax_, ay_, ex, ey, color=RED, lw=1.5, alpha=0.6 * prog)

	# Text
	pt = ease(clamp((t - 0.3) / 0.4, 0, 1), "out")
	if pt > 0:
		ctx.text(cx, cy + 50, "Traditional IDS is Reactive", size=34, color=WHITE, glow=(3, RED), weight="bold", alpha=pt)
		ctx.text(cx, cy - 20, "Detects AFTER the breach", size=20, color=RED, alpha=pt)
		ctx.text(cx, cy - 70, "Misses attack trajectory", size=18, color=GRAY, alpha=pt * 0.8)

	# Solution
	st = ease(clamp((t - 0.65) / 0.3, 0, 1), "out")
	if st > 0:
		ctx.rect(cx - 200, 200, 400, 50, fc="#001a15", ec=GREEN, alpha=st)
		ctx.text(cx, 225, "▶ NetSentinel = FORECAST", size=20, color=GREEN, weight="bold", alpha=st)

	ctx._draw_particles(f)


def scene_pipeline(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2
	phases = ["INGEST", "WORLD MODEL", "MITRE MAP", "TRIAGE", "ALERT"]
	colors = [GRAY, CYAN, PURPLE, AMBER, GREEN]
	n = len(phases)
	spacing = 300
	start_x = cx - (n - 1) * spacing / 2

	for i, (phase, col) in enumerate(zip(phases, colors)):
		px = start_x + i * spacing
		py = cy
		box_alpha = ease(clamp((t - i * 0.06) / 0.25, 0, 1), "out")
		if box_alpha > 0:
			w_, h_ = 160, 90
			ctx.rect(px - w_ / 2, py - h_ / 2, w_, h_, fc="#0a0e1a", ec=col, alpha=box_alpha)
			ctx.text(px, py + 10, phase, size=14, color=col, weight="bold", alpha=box_alpha)
			ctx.text(px, py - 22, f"P{i+1}", size=10, color=GRAY, alpha=box_alpha * 0.7)

		if i < n - 1:
			next_px = start_x + (i + 1) * spacing
			ctx.line(px + 80, py, next_px - 80, py, color=GRAY, lw=1, alpha=0.4 * box_alpha)
			pkt_t = ((f * 2 + i * 15) % 60) / 60
			pkt_x = lerp(px + 90, next_px - 90, pkt_t)
			pkt_alpha = 0.8 * box_alpha * (1 - abs(pkt_t - 0.5) * 2)
			ctx.circle(pkt_x, py, 5, fc=CYAN, ec=CYAN, lw=0, alpha=pkt_alpha)
			for j in range(3):
				tt = max(0, pkt_t - j * 0.04)
				tx = lerp(px + 90, next_px - 90, tt)
				ctx.circle(tx, py, 3 - j, fc=CYAN, ec="none", lw=0, alpha=pkt_alpha * 0.3)

	# K-step forecast
	kt = ease(clamp((t - 0.5) / 0.3, 0, 1), "out")
	if kt > 0:
		ctx.text(cx, cy - 100, "K=5 Forward Rollout → P(Sₚ₊₁) ... P(Sₚ₊₅)", size=16, color=CYAN, alpha=kt, glow=(2, "#003344"))
		bar_y = cy - 140
		for k in range(5):
			prob = 0.45 + 0.45 * (k / 5)
			bw = 18
			bh = prob * 50
			bx = cx - 60 + k * 30
			ctx.bar(bx, bar_y, bw, bh, fc=CYAN, ec=CYAN, alpha=kt * 0.8)
			ctx.text(bx + bw / 2, bar_y - 18, f"t+{k+1}", size=9, color=GRAY, alpha=kt)

	ctx._draw_particles(f)


def scene_models(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	nodes = [
		(cx - 320, cy + 180, "LSTM", "0.35", CYAN),
		(cx + 320, cy + 180, "Transformer", "0.35", PURPLE),
		(cx, cy - 80, "GNN/TGAT", "0.30", AMBER),
	]

	for i in range(3):
		for j in range(i + 1, 3):
			x1, y1, *_ = nodes[i]
			x2, y2, *_ = nodes[j]
			ctx.line(x1, y1, x2, y2, color=GRAY, lw=1, alpha=0.3)

	inp_t = ease(clamp((t - 0.05) / 0.2, 0, 1), "out")
	if inp_t > 0:
		ctx.rect(cx - 80, cy + 240, 160, 40, fc="#0a0e1a", ec=CYAN, alpha=inp_t)
		ctx.text(cx, cy + 260, "Input Sₚ (32D)", size=12, color=WHITE, alpha=inp_t)
		for x, y, *_ in nodes:
			ctx.line(cx, cy + 240, x, y, color=CYAN, lw=1, alpha=0.5 * inp_t)

	for i, (x, y, name, weight, col) in enumerate(nodes):
		nt = ease(clamp((t - 0.15 - i * 0.08) / 0.3, 0, 1), "out")
		if nt > 0:
			r = 55
			ctx.circle(x, y, r, fc="#0a0e1a", ec=col, lw=2, alpha=nt)
			ctx.text(x, y + 5, name, size=14, color=WHITE, weight="bold", alpha=nt)
			ctx.text(x, y - 22, f"w = {weight}", size=10, color=col, alpha=nt)
			pulse = 0.5 + 0.5 * np.sin(f * 0.2 + i * 2)
			ctx.circle(x, y, r * 0.4 * pulse, fc=col, ec="none", lw=0, alpha=nt * 0.3)

	fus_t = ease(clamp((t - 0.55) / 0.25, 0, 1), "out")
	if fus_t > 0:
		out_x, out_y = cx, cy + 60
		ctx.circle(out_x, out_y, 40, fc="#0a0e1a", ec=GREEN, lw=2, alpha=fus_t)
		ctx.text(out_x, out_y, "Ensemble", size=10, color=WHITE, alpha=fus_t)
		ctx.text(out_x, out_y - 18, "Forecast", size=9, color=GREEN, alpha=fus_t)
		for x, y, *_ in nodes:
			ctx.line(x, y, out_x, out_y, color=col, lw=1.5, alpha=0.6 * fus_t)

	lt = ease(clamp((t - 0.7) / 0.2, 0, 1), "out")
	if lt > 0:
		ctx.text(cx, 120, "LSTM + Transformer + TGAT → World Model Ensemble",
			size=16, color=WHITE, alpha=lt, glow=(2, "#333333"))

	ctx._draw_particles(f)


def scene_mitre(ctx, f, total):
	t = f / total
	tactics = [
		("Recon", "#4a9eff", "LOW"),
		("Initial Access", "#7c6fff", "MED"),
		("Execution", "#b347ea", "HIGH"),
		("Persistence", "#ff7b00", "HIGH"),
		("Priv Esc", "#ff5500", "HIGH"),
		("Cred Access", "#ff3300", "HIGH"),
		("Discovery", "#ff2244", "CRIT"),
		("Lateral Mvmt", "#ff0055", "CRIT"),
		("Collection", "#ff2266", "CRIT"),
		("C2", "#ff0044", "CRIT"),
		("Exfil", "#ff0022", "CRIT"),
		("Impact", "#ff0000", "MAX"),
	]
	n = len(tactics)
	box_w = 110
	gap = 16
	total_w = n * box_w + (n - 1) * gap
	y_box = H / 2 - 30
	x_start = (W - total_w) / 2

	for i, (name, col, lvl) in enumerate(tactics):
		bx = x_start + i * (box_w + gap)
		activate_t = ease(clamp((t - i * 0.04) / 0.2, 0, 1), "in")
		if activate_t <= 0:
			continue

		ctx.rect(bx, y_box, box_w, 64, fc="#0d0a14", ec=col, alpha=0.3 + 0.7 * activate_t)
		ctx.bar(bx, y_box + 50, box_w * activate_t, 8, fc=col, ec="none", alpha=0.8)
		ctx.text(bx + box_w / 2, y_box + 26, name, size=9, color=WHITE, weight="bold", alpha=activate_t)
		ctx.text(bx + box_w / 2, y_box + 12, lvl, size=7, color=col, alpha=activate_t)

		if i < n - 1:
			ax1 = bx + box_w
			ax2 = bx + box_w + gap
			ctx.line(ax1, y_box + 32, ax2, y_box + 32, color=GRAY, lw=1, alpha=0.4 * activate_t)

	title_t = ease(clamp((t - 0.1) / 0.3, 0, 1), "out")
	if title_t > 0:
		ctx.text(W / 2, y_box + 110, "MITRE ATT&CK Enterprise Tactics (14 Tactics)", size=18, color=WHITE, weight="bold", alpha=title_t)
		ctx.text(W / 2, y_box + 82, "NetSentinel forecasts progression through the kill chain → early intervention", size=12, color=CYAN, alpha=title_t * 0.7)

	ctx._draw_particles(f)


def scene_forecast(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	# Current state
	st0_t = ease(clamp(t / 0.2, 0, 1), "out")
	if st0_t > 0:
		ctx.circle(cx - 350, cy, 55, fc="#0a1520", ec=CYAN, lw=3, alpha=st0_t)
		ctx.text(cx - 350, cy, "Sₚ", size=26, color=CYAN, weight="bold", alpha=st0_t)
		ctx.text(cx - 350, cy - 38, "Current State", size=10, color=GRAY, alpha=st0_t)

	for k in range(5):
		kt = ease(clamp((t - 0.15 - k * 0.08) / 0.3, 0, 1), "out")
		if kt <= 0:
			continue
		px = cx - 350 + (k + 1) * 160
		py = cy
		prob = 0.45 + k * 0.12
		prob = min(prob, 0.95)

		ctx.line(cx - 350 + 55 + k * 160, cy, px - 55, cy, color=CYAN, lw=1.5, alpha=kt * 0.5)

		r = 30 + k * 6
		intensity = int(255 * prob)
		col = f"#ff{255 - intensity:02x}{intensity // 3:02x}"
		ctx.circle(px, py, r, fc="#0d0a14", ec=col, lw=2.5, alpha=kt)
		ctx.text(px, py, f"t+{k+1}", size=12, color=WHITE, weight="bold", alpha=kt)
		ctx.text(px, py - 38, f"P={prob:.2f}", size=9, color=col, alpha=kt)

		dot_t = ((f + k * 20) % 40) / 40
		dot_x = lerp(cx - 295 + k * 160, px - 55, dot_t)
		ctx.circle(dot_x, cy, 4, fc=CYAN, ec=CYAN, lw=0, alpha=kt * 0.7)

	ft = ease(clamp((t - 0.7) / 0.25, 0, 1), "out")
	if ft > 0:
		ctx.text(cx, 140, "P(Sₚₒₖ | Sₚ, Gₚ) where k = 1...5", size=16, color=WHITE, alpha=ft, glow=(2, "#333333"))
		ctx.text(cx, 105, "Each step predicts the next network state", size=12, color=CYAN, alpha=ft * 0.7)

	ctx._draw_particles(f)


def scene_dashboard(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	# Gauge arc background
	gauge_cx, gauge_cy = cx, cy + 60
	gauge_r = 200
	bg_arc = mpatches.Wedge((gauge_cx, gauge_cy), gauge_r, 0, 180, width=28,
		facecolor="#111122", edgecolor=GRAY, linewidth=1, zorder=2)
	ctx.ax.add_patch(bg_arc)
	ctx.elements.append(bg_arc)

	seg_colors = [GREEN, AMBER, CYAN, RED]
	seg_lims = [0.25, 0.50, 0.75, 1.0]
	for sc, sl in zip(seg_colors, seg_lims):
		ang = 180 + sl * 180
		seg = mpatches.Wedge((gauge_cx, gauge_cy), gauge_r, 180, ang, width=28,
			facecolor=sc, edgecolor="none", alpha=0.25, zorder=3)
		ctx.ax.add_patch(seg)
		ctx.elements.append(seg)

	# Needle
	risk_t = ease(clamp(t / 0.6, 0, 1), "inout")
	risk = 0.55 + 0.40 * risk_t
	needle_ang = np.radians(180 + risk * 180)
	nx = gauge_cx + (gauge_r - 40) * np.cos(needle_ang)
	ny = gauge_cy + (gauge_r - 40) * np.sin(needle_ang)
	ctx.line(gauge_cx, gauge_cy, nx, ny, color=RED if risk > 0.7 else AMBER, lw=4, alpha=1, zorder=6)
	ctx.circle(gauge_cx, gauge_cy, 10, fc=WHITE, ec=CYAN, lw=2, zorder=7)

	# Risk text
	rtxt_t = ease(clamp((t - 0.3) / 0.3, 0, 1), "out")
	if rtxt_t > 0:
		ctx.text(gauge_cx, gauge_cy - 60, f"{risk:.0%}", size=42,
			color=RED if risk > 0.7 else AMBER, weight="bold", alpha=rtxt_t)
		lvl = "CRITICAL" if risk > 0.7 else "WARNING"
		ctx.text(gauge_cx, gauge_cy - 90, lvl, size=14, color=RED, alpha=rtxt_t)

	# Probability bars
	bar_data = [
		("Reconnaissance", 0.20, CYAN),
		("Lateral Mvmt", 0.87, RED),
		("Exfiltration", 0.62, AMBER),
		("Impact", 0.34, PURPLE),
	]
	bar_t = ease(clamp((t - 0.5) / 0.3, 0, 1), "out")
	if bar_t > 0:
		bx = 200
		by = 120
		for i, (label, val, col) in enumerate(bar_data):
			bby = by + i * 50
			ctx.text(bx, bby + 10, label, size=11, color=WHITE, alpha=bar_t)
			ctx.bar(bx + 160, bby, 300 * bar_t, 18, fc="#111122", ec=GRAY, alpha=bar_t)
			ctx.bar(bx + 160, bby, 300 * val * bar_t, 18, fc=col, ec="none", alpha=bar_t)
			ctx.text(bx + 490, bby + 10, f"{val:.0%}", size=11, color=col, alpha=bar_t)

	ctx._draw_particles(f)


def scene_outro(ctx, f, total):
	t = f / total
	cx, cy = W / 2, H / 2

	for i in range(4):
		rr = 60 + i * 55 + 15 * np.sin(f * 0.05 + i)
		ring = mpatches.Circle((cx, cy + 40), rr, facecolor="none",
			edgecolor=CYAN, linewidth=1.5, alpha=0.15 + 0.1 * i, zorder=2)
		ctx.ax.add_patch(ring)
		ctx.elements.append(ring)

	t1 = ease(clamp((t - 0.05) / 0.4, 0, 1), "out")
	if t1 > 0:
		ctx.text(cx, cy + 40, "NetSentinel AI", size=68, color=WHITE, glow=(6, CYAN), weight="bold", alpha=t1)

	t2 = ease(clamp((t - 0.35) / 0.4, 0, 1), "out")
	if t2 > 0:
		ctx.text(cx, cy - 40, "AI-Based Network Attack Forecasting", size=22, color=CYAN, alpha=t2)
		ctx.text(cx, cy - 80, "World Models · K-Step Prediction · MITRE ATT&CK · SHAP Explainability",
			size=13, color=WHITE, alpha=t2 * 0.7)

	t3 = ease(clamp((t - 0.65) / 0.3, 0, 1), "out")
	if t3 > 0:
		ctx.text(cx, cy - 150, "SIH 2026 | NTRO | BlockChain & Cybersecurity", size=13, color=RED, alpha=t3)
		ctx.text(cx, cy - 178, "github.com/netsentinel-ai/netsentinel-ai", size=11, color=GRAY, alpha=t3 * 0.7)

	ctx._draw_particles(f)

# ── Master controller ─────────────────────────────────────────────────────────

SCENES = [
	(scene_title, 150),
	(scene_problem, 150),
	(scene_pipeline, 150),
	(scene_models, 150),
	(scene_mitre, 165),
	(scene_forecast, 150),
	(scene_dashboard, 150),
	(scene_outro, 120),
]

def render_frames():
	print(" [frames] Rendering animation frames ...")
	os.makedirs(FRAMES_DIR, exist_ok=True)
	os.makedirs(AUDIO_DIR, exist_ok=True)

	frame_idx = 0
	for scene_fn, n_frames in SCENES:
		ctx = FrameCtx()
		print(f" scene '{scene_fn.__name__}' - {n_frames} frames")
		for f in range(n_frames):
			path = os.path.join(FRAMES_DIR, f"frame_{frame_idx:05d}.png")
			scene_fn(ctx, f, n_frames)
			ctx.save_frame(path)
			frame_idx += 1
		plt.close(ctx.fig)
	return frame_idx


def mux_video(audio_path, out_path):
	print(" [ffmpeg] Composing final video ...")
	pattern = os.path.join(FRAMES_DIR, "frame_%05d.png")
	cmd = (
		f'ffmpeg -y -framerate {FPS} -i "{pattern}" '
		f'-i "{audio_path}" '
		f'-c:v libx264 -preset slow -crf 18 -pix_fmt yuv420p '
		f'-c:a aac -b:a 192k -shortest -movflags +faststart '
		f'"{out_path}"'
	)
	ret = os.system(cmd + " 2>/dev/null")
	if ret != 0:
		print(" [ffmpeg] First attempt failed, trying fallback ...")
		cmd2 = (
			f'ffmpeg -y -framerate {FPS} -i "{pattern}" '
			f'-c:v libx264 -preset fast -crf 20 -pix_fmt yuv420p '
			f'"{out_path}"'
		)
		ret2 = os.system(cmd2 + " 2>/dev/null")
		if ret2 != 0:
			raise RuntimeError("ffmpeg failed. Is it installed? brew install ffmpeg")


def main():
	t0 = time.time()
	print("=" * 60)
	print(" NetSentinel AI -- Premium Motion Video Renderer")
	print("=" * 60)
	total_frames = sum(n for _, n in SCENES)
	print(f" Scenes: {len(SCENES)}")
	print(f" Total frames: {total_frames} @ {FPS}fps")
	print(f" Resolution: {W}x{H}")
	print()

	n = render_frames()
	print(f" -> {n} frames written.")

	audio_path = build_audio()
	mux_video(audio_path, OUT_PATH)

	size_mb = os.path.getsize(OUT_PATH) / 1e6
	elapsed = time.time() - t0
	print()
	print(f" Done! {OUT_PATH}")
	print(f" Size: {size_mb:.1f} MB | Time: {elapsed:.1f}s")
	print("=" * 60)


if __name__ == "__main__":
	main()
