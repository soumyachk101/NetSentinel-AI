#!/usr/bin/env python3
"""NetSentinel AI - Premium Motion Video Generator (moviepy 2.x)"""

import os
import math
import random
from PIL import Image, ImageDraw, ImageFont
import numpy as np

from moviepy import (
	ImageClip, AudioClip, CompositeAudioClip,
	CompositeVideoClip, TextClip, AudioArrayClip,
)
from moviepy.audio.fx import AudioFadeIn, AudioFadeOut
from moviepy.video.fx import FadeIn, FadeOut, Resize

OUTPUT = "/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/NetSentinel_AI_Presentation.mp4"
BASE = "/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153"
FPS = 24
RES = (1920, 1080)
TRANS = 1.0

SCENES = [
	("scene1_title.png", "NetSentinel AI", "Intelligent Network Fault Detection & Self-Healing", 8.0, 1.0, 1.08),
	("scene2_overview.png", "The Challenge", "Network failures cause massive downtime and financial losses", 7.0, 1.0, 1.06),
	("frontend/scene3_visualization.png", "80% of Issues", "Common network faults can be predicted before they happen", 7.0, 1.05, 1.0),
	("frontend/scene4_probability.png", "AI-Powered Predictions", "Real-time probability scoring for every network node", 8.0, 1.0, 1.08),
	("scene5_mitre.png", "Live Operations Dashboard", "Monitor, predict, and resolve - all in one place", 8.0, 1.0, 1.06),
	("scene6_cicd.png", "Production-Ready Architecture", "CI/CD pipelines, Docker containers, and scalable APIs", 7.0, 1.0, 1.05),
	("scene7_technology.png", "Built With Modern Tech", "FastAPI + React + PostgreSQL + AI/ML + Docker", 7.0, 1.02, 1.0),
	("scene8_final.png", "Thank You", "NetSentinel AI - SIH 2026", 6.0, 1.0, 1.1),
]


def make_vignette(dur):
	W, H = RES
	y = np.linspace(-1, 1, H)
	x = np.linspace(-1, 1, W)
	X, Y = np.meshgrid(x, y)
	d = np.sqrt(X**2 + Y**2)
	vig = np.clip(1.0 - d * 0.35, 0.0, 1.0)
	arr = np.stack([(vig * 255).astype(np.uint8)] * 3, axis=2)
	return ImageClip(arr, duration=dur)


def ken_burns(clip, zs, ze):
	dur = clip.duration
	rf = lambda t: zs + (ze - zs) * (0.5 - 0.5 * math.cos((t / dur) * math.pi))
	return clip.with_effects([Resize(rf)])


def text_overlay(base, text, sub, dur):
	items = [base]
	if text:
		t = TextClip(text=text, font_size=72, color="white", font="/System/Library/Fonts/ArialHB.ttc",
			size=(RES[0]-200, None), method="caption", text_align="center")
		t = t.with_position("center").with_duration(dur)
		t = t.with_effects([FadeIn(1.5), FadeOut(1.5)])
		items.append(t)
	if sub:
		s = TextClip(text=sub, font_size=36, color="#aaaaaa", font="/System/Library/Fonts/ArialHB.ttc",
			size=(RES[0]-300, None), method="caption", text_align="center")
		s = s.with_position(("center", RES[1]-180)).with_duration(dur)
		s = s.with_effects([FadeIn(2.0), FadeOut(2.0)])
		items.append(s)
	return CompositeVideoClip(items, size=RES)


def make_audio_array(dur, freqs, vol=0.06, bf=None, pulse=False):
	fps = 44100
	n = int(fps * dur)
	t = np.linspace(0, dur, n)
	audio = np.zeros(n, dtype=np.float64)
	for i, f in enumerate(freqs):
		a = vol / (i + 1)
		audio += a * np.sin(2 * np.pi * f * t)
		audio += a * 0.3 * np.sin(2 * np.pi * (f * 1.002) * t)
	if bf:
		audio += 0.25 * np.sin(2 * np.pi * bf * t)
		audio += 0.12 * np.sin(2 * np.pi * bf * 2 * t)
		audio += 0.06 * np.sin(2 * np.pi * bf * 3 * t)
	audio *= 1.0 + 0.2 * np.sin(2 * np.pi * 0.08 * t)
	if pulse:
		p = 0.5 + 0.5 * np.sin(2 * np.pi * 0.4 * t)
		audio += 0.04 * np.sin(2 * np.pi * 120 * t) * p
		audio += 0.008 * np.random.normal(0, 1, n)
	fade = int(1.5 * fps)
	audio[:fade] *= np.linspace(0, 1, fade)
	audio[-fade:] *= np.linspace(1, 0, fade)
	mx = np.max(np.abs(audio))
	if mx > 0:
		audio = audio / mx * vol
	stereo = np.column_stack([audio, audio]).astype(np.float32)
	return stereo, fps


def triumphant_array(dur):
	fps = 44100
	n = int(fps * dur)
	t = np.linspace(0, dur, n)
	audio = np.zeros(n, dtype=np.float64)
	freqs = [261.63, 329.63, 392.0, 523.25]
	for i, f in enumerate(freqs):
		a = 0.05 / (i + 1)
		audio += a * np.sin(2 * np.pi * f * t)
	audio *= np.linspace(0.3, 1.0, n)
	audio += np.maximum(np.sin(2 * np.pi * 2.5 * t), 0) * 0.03
	fade = int(2.0 * fps)
	audio[:fade] *= np.linspace(0, 1, fade)
	audio[-fade:] *= np.linspace(1, 0, fade)
	mx = np.max(np.abs(audio))
	if mx > 0:
		audio = audio / mx * 0.15
	stereo = np.column_stack([audio, audio]).astype(np.float32)
	return stereo, fps


def scene_audio(idx, dur):
	if idx == 7:
		arr, fps = triumphant_array(dur)
	else:
		freqs_map = {
			0: ([110, 164.81, 220], 0.04, 55, False),
			1: ([], 0.07, 65, True),
			2: ([130.81, 196, 261.63], 0.05, 65, False),
			3: ([220, 277.18, 329.63], 0.04, 73, True),
			4: ([146.83, 220, 293.66], 0.05, 73, False),
			5: ([164.81, 246.94, 329.63], 0.05, 82, False),
			6: ([174.61, 261.63, 349.23], 0.05, 82, False),
		}
		freqs, vol, bf, pulse = freqs_map[idx]
		arr, fps = make_audio_array(dur, freqs, vol=vol, bf=bf, pulse=pulse)
	return AudioArrayClip(arr, fps=fps)


# MAIN
print("=" * 60)
print(" NetSentinel AI - Premium Motion Video (moviepy 2.x)")
print("=" * 60)

clips = []
audios = []
total = 0.0

for i, (img, text, sub, dur, zs, ze) in enumerate(SCENES):
	path = os.path.join(BASE, img)
	print(f"\n [{i+1}/{len(SCENES)}] Loading: {img}")
	if not os.path.exists(path):
		print(f" WARNING: {path} not found! Skipping.")
		continue
	ic = ImageClip(path, duration=dur)
	sc = RES[0] / ic.w
	ic = ic.with_effects([Resize(sc)])
	ic = ken_burns(ic, zs, ze)
	vig = make_vignette(dur)
	ic = CompositeVideoClip([ic, vig], size=RES)
	ic = text_overlay(ic, text, sub, dur)
	if i > 0:
		ic = ic.with_effects([FadeIn(TRANS)])
	if i < len(SCENES) - 1:
		ic = ic.with_effects([FadeOut(TRANS)])
	clips.append(ic)
	audios.append(scene_audio(i, dur))
	total += dur

print(f"\n Total scenes: {len(clips)}, Duration: {total:.1f}s")

if not clips:
	print("ERROR: No clips loaded! Check image paths.")
	exit(1)

print("\n" + "=" * 60)
print(" Composing final video...")
print("=" * 60)

final_v = CompositeVideoClip(clips, size=RES).with_duration(total)
final_a = CompositeAudioClip(audios).with_duration(total)
final_a = final_a.with_effects([AudioFadeIn(2.0), AudioFadeOut(4.0)])
final_v = final_v.with_audio(final_a)

print(f"\n Rendering {RES[0]}x{RES[1]} @ {FPS}fps")
print(f" Output: {OUTPUT}")
print(" Rendering... (1-3 minutes)")

final_v.write_videofile(
	OUTPUT, fps=FPS, codec="libx264", audio_codec="aac",
	audio_fps=44100, bitrate="8000k", audio_bitrate="320k",
	threads=4, logger="bar",
)

sz = os.path.getsize(OUTPUT) / (1024 * 1024)
print(f"\n{'=' * 60}")
print(" VIDEO READY!")
print("=" * 60)
print(f" File: {OUTPUT}")
print(f" Size: {sz:.1f} MB")
print(f" Res: {RES[0]}x{RES[1]} @ {FPS}fps")
print(f" Dur: {total:.1f}s")
print("=" * 60)

final_v.close()
final_a.close()
for c in clips:
	c.close()
for x in audios:
	x.close()
