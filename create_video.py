#!/usr/bin/env python3
"""NetSentinel AI - Premium Motion Video Generator"""

import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import (
 ImageClip,
 AudioClip,
 CompositeAudioClip,
 CompositeVideoClip,
 TextClip,
)
from moviepy.audio.fx import AudioFadeIn, AudioFadeOut
from moviepy.video.fx import FadeIn, FadeOut, Resize

OUTPUT = '/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/NetSentinel_AI_Presentation.mp4'
FRONTEND = '/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/frontend'
PROJECT_ROOT = '/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153'
FPS = 24
RES = (1920, 1080)
TRANS = 1.0

os.makedirs(FRONTEND, exist_ok=True)


def generate_scene3(w=1920, h=1080, out=None):
    """Create a 1920x1080 dark gradient image with 'PREDICTIVE ANALYTICS' text."""
    if out is None:
        out = os.path.join(FRONTEND, 'scene3_visualization.png')

    x = np.linspace(0, 1, w)
    y = np.linspace(0, 1, h)
    X, Y = np.meshgrid(x, y)
    diag = (X + Y) / 2.0

    r = (10 + 30 * diag).astype(np.uint8)
    g = (15 + 40 * diag).astype(np.uint8)
    b = (40 + 120 * (1 - diag)).astype(np.uint8)

    cx, cy = w // 2, h // 2
    yy, xx = np.indices((h, w))
    dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    rad = np.clip(1.0 - (dist / (max(w, h) * 0.55)), 0.0, 1.0)[:, :, None]

    base = np.stack([r, g, b], axis=2)
    highlight = np.stack([
        (30 + 40 * rad[:, :, 0]).astype(np.uint8),
        (20 + 30 * rad[:, :, 0]).astype(np.uint8),
        (60 + 80 * rad[:, :, 0]).astype(np.uint8),
    ], axis=2)
    img_arr = ((base.astype(np.float32) * 0.55) +
               (highlight.astype(np.float32) * rad * 0.6)).clip(0, 255).astype(np.uint8)
    img = Image.fromarray(img_arr, mode='RGB')

    draw = ImageDraw.Draw(img)
    title = 'PREDICTIVE ANALYTICS'
    subtitle = 'Forecast faults before they strike'

    try:
        font_title = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 96)
        font_sub = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 40)
    except Exception:
        try:
            font_title = ImageFont.truetype('/Library/Fonts/Arial.ttf', 96)
            font_sub = ImageFont.truetype('/Library/Fonts/Arial.ttf', 40)
        except Exception:
            font_title = ImageFont.load_default()
            font_sub = ImageFont.load_default()

    def _draw_centered(text, y, font, fill, shadow=True):
        bbox = draw.textbbox((0, 0), text, font=font)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        x_pos = (w - tw) // 2
        if shadow:
            draw.text((x_pos + 3, y + 3), text, font=font, fill=(0, 0, 0))
        draw.text((x_pos, y), text, font=font, fill=fill)

    for off in [(6, 6), (4, 4), (2, 2)]:
        draw.text(((w - draw.textbbox((0, 0), title, font=font_title)[2]) // 2 + off[0],
                   h // 2 - 80 + off[1]), title, font=font_title, fill=(0, 80, 120))
    _draw_centered(title, h // 2 - 80, font_title, (200, 240, 255))
    _draw_centered(subtitle, h // 2 + 40, font_sub, (160, 200, 220))

    img.save(out, 'PNG')
    return out


def generate_scene4(w=1920, h=1080, out=None):
 """Create a 1920x1080 dark image with glowing radar-like concentric circles
 and 'PROBABILITY SCORING' text."""
 if out is None:
 out = os.path.join(FRONTEND, 'scene4_probability.png')

 base = np.zeros((h, w, 3), dtype=np.uint8)
 base[..., 0] = 6
 base[..., 1] = 10
 base[..., 2] = 24

 yy, xx = np.indices((h, w))
 cx, cy = w // 2, h // 2
 dist = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
 angle = np.arctan2(yy - cy, xx - cx)

 ring_img = np.zeros_like(base, dtype=np.float32)
 radii = [120, 240, 360, 480, 600]
 for r in radii:
 ring = np.exp(-((dist - r) ** 2) / (2 * 6 ** 2))
 ring_img[..., 0] += ring * 30
 ring_img[..., 1] += ring * 200
 ring_img[..., 2] += ring * 220

 cross = (np.abs(xx - cx) < 2) | (np.abs(yy - cy) < 2)
 ring_img[cross] = np.maximum(ring_img[cross], [40, 120, 140])

 beam_angle = math.radians(-35)
 diff = (angle - beam_angle + np.pi) % (2 * np.pi) - np.pi
 sweep = np.clip(1.0 - np.abs(diff) / math.radians(28), 0.0, 1.0)
 sweep = sweep ** 2
 falloff = np.clip(1.0 - dist / 650.0, 0.0, 1.0)[:, :, None]
 ring_img += np.stack([
 sweep * falloff[..., 0] * 25,
 sweep * falloff[..., 0] * 110,
 sweep * falloff[..., 0] * 130,
 ], axis=2)

 rng = np.random.default_rng(42)
 for _ in range(18):
 bx = int(rng.integers(cx - 540, cx + 540))
 by = int(rng.integers(cy - 340, cy + 340))
 d2 = np.sqrt((bx - cx) ** 2 + (by - cy) ** 2)
 if d2 > 600:
 continue
 br = 14
 yy_b = np.arange(max(0, by - br * 3), min(h, by + br * 3))
 xx_b = np.arange(max(0, bx - br * 3), min(w, bx + br * 3))
 if len(yy_b) == 0 or len(xx_b) == 0:
 continue
 YY, XX = np.meshgrid(yy_b, xx_b, indexing='ij')
 blip = np.exp(-((XX - bx) ** 2 + (YY - by) ** 2) / (2 * (br / 2) ** 2))
 intensity = rng.uniform(0.4, 1.0)
 ring_img[YY, XX, 0] += blip * intensity * 80
 ring_img[YY, XX, 1] += blip * intensity * 220
 ring_img[YY, XX, 2] += blip * intensity * 200

 combined = base.astype(np.float32) + ring_img
 combined = np.clip(combined, 0, 255).astype(np.uint8)
 img = Image.fromarray(combined, mode='RGB')

 draw = ImageDraw.Draw(img)
 title = 'PROBABILITY SCORING'
 subtitle = 'Real-time risk assessment for every node'

 try:
 font_title = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 88)
 font_sub = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 38)
 except Exception:
 try:
 font_title = ImageFont.truetype('/Library/Fonts/Arial.ttf', 88)
 font_sub = ImageFont.truetype('/Library/Fonts/Arial.ttf', 38)
 except Exception:
 font_title = ImageFont.load_default()
 font_sub = ImageFont.load_default()

 bbox = draw.textbbox((0, 0), title, font=font_title)
 tw = bbox[2] - bbox[0]
 th = bbox[3] - bbox[1]
 x_pos = (w - tw) // 2
 y_pos = h - 220

 for off in [(6, 6), (4, 4), (2, 2)]:
 draw.text((x_pos + off[0], y_pos + off[1]), title,
 font=font_title, fill=(0, 60, 90))
 draw.text((x_pos, y_pos), title, font=font_title, fill=(220, 245, 255))

 sbbox = draw.textbbox((0, 0), subtitle, font=font_sub)
 sw = sbbox[2] - sbbox[0]
 sx = (w - sw) // 2
 sy = y_pos + th + 30
 draw.text((sx + 2, sy + 2), subtitle, font=font_sub, fill=(0, 0, 0))
 draw.text((sx, sy), subtitle, font=font_sub, fill=(160, 200, 220))

 img.save(out, 'PNG')
 return out


SCENES = [
 ('scene1_title.png', 'NetSentinel AI',
 'Intelligent Network Fault Detection & Self-Healing', 8.0, 1.0, 1.08, 'root'),
 ('scene2_overview.png', 'The Challenge',
 'Network failures cause massive downtime and financial losses', 7.0, 1.0, 1.06, 'root'),
 ('scene3_visualization.png', '80% of Issues',
 'Common network faults can be predicted before they happen', 7.0, 1.05, 1.0, 'generated'),
 ('scene4_probability.png', 'AI-Powered Predictions',
 'Real-time probability scoring for every network node', 8.0, 1.0, 1.08, 'generated'),
 ('scene5_mitre.png', 'Live Operations Dashboard',
 'Monitor, predict, and resolve - all in one place', 8.0, 1.0, 1.06, 'root'),
 ('scene6_cicd.png', 'Production-Ready Architecture',
 'CI/CD pipelines, Docker containers, and scalable APIs', 7.0, 1.0, 1.05, 'root'),
 ('scene7_technology.png', 'Built With Modern Tech',
 'FastAPI + React + PostgreSQL + AI/ML + Docker', 7.0, 1.02, 1.0, 'root'),
 ('scene8_final.png', 'Thank You',
 'NetSentinel AI - SIH 2025', 6.0, 1.0, 1.1, 'root'),
]


def resolve_scene_path(img_name, source):
 """Return absolute path for a scene image given its source bucket."""
 if source == 'generated':
 return os.path.join(FRONTEND, img_name)
 return os.path.join(PROJECT_ROOT, img_name)


def make_vignette(dur):
 W, H = RES
 x = np.linspace(-1, 1, W)
 y = np.linspace(-1, 1, H)
 X, Y = np.meshgrid(x, y)
 d = np.sqrt(X ** 2 + Y ** 2)
 vig = np.clip(1.0 - d * 0.35, 0.0, 1.0)
 vi = np.stack([(vig * 255).astype(np.uint8)] * 3, axis=2)
 return ImageClip(vi, duration=dur)


def ken_burns(clip, zs, ze):
 dur = clip.duration

 def rf(t):
 p = t / dur
 e = 0.5 - 0.5 * math.cos(p * math.pi)
 return zs + (ze - zs) * e
 return clip.with_effects([Resize(rf)])


def text_overlay(base, text, sub, dur):
 items = [base]
 if text:
 t = TextClip(text=text, font_size=72, color="white",
 font="Arial-Bold", size=(RES[0] - 200, None),
 method="caption", text_align="center")
 t = t.with_position("center").with_duration(dur)
 t = t.with_effects([FadeIn(1.5), FadeOut(1.5)])
 items.append(t)
 if sub:
 s = TextClip(text=sub, font_size=36, color="#aaaaaa",
 font="Arial", size=(RES[0] - 300, None),
 method="caption", text_align="center")
 s = s.with_position(("center", RES[1] - 180)).with_duration(dur)
 s = s.with_effects([FadeIn(2.0), FadeOut(2.0)])
 items.append(s)
 return CompositeVideoClip(items, size=RES)


def gen_audio(dur, freqs, vol=0.06, bf=None, pulse=False):
 fps = 44100
 n = int(fps * dur)
 t = np.linspace(0, dur, n)
 audio = np.zeros(n)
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
 f1 = int(1.5 * fps)
 audio[:f1] *= np.linspace(0, 1, f1)
 audio[-f1:] *= np.linspace(1, 0, f1)
 mx = np.max(np.abs(audio))
 if mx > 0:
 audio = audio / mx * vol
 stereo = np.column_stack([audio, audio]).astype(np.float32)
 return AudioClip(stereo, duration=dur, fps=fps)


def triumphant(dur):
 fps = 44100
 n = int(fps * dur)
 t = np.linspace(0, dur, n)
 audio = np.zeros(n)
 freqs = [261.63, 329.63, 392.0, 523.25]
 for i, f in enumerate(freqs):
 a = 0.05 / (i + 1)
 audio += a * np.sin(2 * np.pi * f * t)
 audio *= np.linspace(0.3, 1.0, n)
 audio += np.maximum(np.sin(2 * np.pi * 2.5 * t), 0) * 0.03
 f2 = int(2.0 * fps)
 audio[:f2] *= np.linspace(0, 1, f2)
 audio[-f2:] *= np.linspace(1, 0, f2)
 mx = np.max(np.abs(audio))
 if mx > 0:
 audio = audio / mx * 0.15
 stereo = np.column_stack([audio, audio]).astype(np.float32)
 return AudioClip(stereo, duration=dur, fps=fps)


def scene_audio(idx, dur):
 if idx == 0:
 return gen_audio(dur, [110, 164.81, 220], vol=0.04, bf=55)
 elif idx == 1:
 return gen_audio(dur, [], vol=0.07, bf=65, pulse=True)
 elif idx == 2:
 return gen_audio(dur, [130.81, 196, 261.63], vol=0.05, bf=65)
 elif idx == 3:
 return gen_audio(dur, [220, 277.18, 329.63], vol=0.04, bf=73, pulse=True)
 elif idx == 4:
 return gen_audio(dur, [146.83, 220, 293.66], vol=0.05, bf=73)
 elif idx == 5:
 return gen_audio(dur, [164.81, 246.94, 329.63], vol=0.05, bf=82)
 elif idx == 6:
 return gen_audio(dur, [174.61, 261.63, 349.23], vol=0.05, bf=82)
 return triumphant(dur)


# MAIN
print("=" * 60)
print(" NetSentinel AI - Premium Motion Video")
print("=" * 60)

print("\n[pre] Generating placeholder images for scenes 3 & 4...")
gen3 = generate_scene3(out=os.path.join(FRONTEND, 'scene3_visualization.png'))
gen4 = generate_scene4(out=os.path.join(FRONTEND, 'scene4_probability.png'))
print(f" + {gen3}")
print(f" + {gen4}")

clips = []
audios = []
total = 0.0

for i, (img, text, sub, dur, zs, ze, source) in enumerate(SCENES):
 path = resolve_scene_path(img, source)
 print(f"\n [{i+1}/{len(SCENES)}] Loading: {path}")
 if not os.path.exists(path):
 print(f' WARNING: {path} not found!')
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

print("\n" + "=" * 60)
print(" Composing final video...")
print("=" * 60)

fv = CompositeVideoClip(clips, size=RES).with_duration(total)
fa = CompositeAudioClip(audios).with_duration(total)
fa = fa.with_effects([AudioFadeIn(2.0), AudioFadeOut(4.0)])
fv = fv.with_audio(fa)

print(f"\n Rendering {RES[0]}x{RES[1]} @ {FPS}fps")
print(f" Duration: {total:.1f}s")
print("\n Rendering... please wait...\n")

fv.write_videofile(OUTPUT, fps=FPS, codec="libx264", audio_codec="aac",
 audio_fps=44100, bitrate="8000k", audio_bitrate="320k",
 threads=4, logger="bar")

sz = os.path.getsize(OUTPUT) / (1024 * 1024)
print("\n" + "=" * 60)
print(" VIDEO READY!")
print("=" * 60)
print(f" File: {OUTPUT}")
print(f" Size: {sz:.1f} MB")
print(f" Res: {RES[0]}x{RES[1]} @ {FPS}fps")
print(f" Dur: {total:.1f}s")
print("=" * 60)

fv.close()
fa.close()
for c in clips:
 c.close()
for x in audios:
 x.close()
