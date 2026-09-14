from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import random

def make_scene3():
 W, H = 1920, 1080
 img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
 draw = ImageDraw.Draw(img)

 # Dark gradient background
 for y in range(H):
 r = int(10 + (30 - 10) * y / H)
 g = int(14 + (20 - 14) * y / H)
 b = int(39 + (80 - 39) * y / H)
 draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

 # Subtle grid pattern overlay (cyan at ~10% opacity)
 for x in range(0, W, 80):
 draw.line([(x, 0), (x, H)], fill=(0, 212, 255, 25))
 for y in range(0, H, 80):
 draw.line([(0, y), (W, y)], fill=(0, 212, 255, 25))

 # Random floating particle dots
 random.seed(42)
 for _ in range(60):
 x = random.randint(0, W)
 y = random.randint(0, H)
 radius = random.choice([2, 3, 4])
 alpha = random.choice([30, 60, 100])
 draw.ellipse([x - radius, y - radius, x + radius, y + radius],
 fill=(0, 212, 255, alpha))

 # Load fonts
 try:
 font_large = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
 font_subtitle = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 44)
 except Exception:
 font_large = ImageFont.load_default()
 font_subtitle = font_large

 # Draw centered text
 center_x, center_y = W // 2, H // 2 - 100

 draw.text((center_x, center_y), "PREDICTIVE", fill=(255, 255, 255, 255),
 font=font_large, anchor="mm")
 draw.text((center_x, center_y + 120), "ANALYTICS", fill=(0, 212, 255, 255),
 font=font_large, anchor="mm")
 draw.text((center_x, center_y + 230), "Forecasting attacks before they execute",
 fill=(170, 170, 170, 255), font=font_subtitle, anchor="mm")

 # Add a subtle glow bar at bottom for cinematic feel
 for y_offset in range(200):
 alpha = int(3 * (1 - y_offset / 200))
 draw.line([(0, H - y_offset), (W, H - y_offset)],
 fill=(0, 212, 255, alpha))

 img = img.convert('RGB')
 img.save('/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/frontend/scene3_visualization.png', quality=95)
 print("Saved scene3_visualization.png")


def make_scene4():
 W, H = 1920, 1080
 img = Image.new('RGBA', (W, H), (10, 14, 39, 255))
 draw = ImageDraw.Draw(img)

 # Deep navy background
 for y in range(H):
 factor = y / H
 r = int(10 + 5 * factor)
 g = int(14 + 3 * factor)
 b = int(39 + 20 * factor)
 draw.line([(0, y), (W, y)], fill=(r, g, b, 255))

 center_x, center_y = W // 2, H // 2 + 20

 # Radar concentric circles
 radar_radius = 280
 for r in [40, 100, 160, 220, 280]:
 # Glow outer ring
 for glow in range(4, 0, -1):
 alpha = int(25 / glow)
 draw.ellipse([center_x - r - glow, center_y - r - glow,
 center_x + r + glow, center_y + r + glow],
 outline=(0, 212, 255, alpha), width=1)
 # Main ring
 draw.ellipse([center_x - r, center_y - r,
 center_x + r, center_y + r],
 outline=(0, 212, 255, 180), width=2)

 # Large sweeping glow arc (top-right quadrant)
 arc_r = 270
 for t in range(0, 90, 2):
 angle_rad = np.deg2rad(t)
 px = center_x + int((arc_r - 5) * np.cos(angle_rad))
 py = center_y - int((arc_r - 5) * np.sin(angle_rad))
 alpha = int(200 * (1 - t / 90))
 draw.ellipse([px - 6, py - 6, px + 6, py + 6],
 fill=(0, 212, 255, alpha))

 # Center crosshair
 cross_len = 30
 draw.line([(center_x - cross_len, center_y), (center_x + cross_len, center_y)],
 fill=(0, 212, 255, 200), width=2)
 draw.line([(center_x, center_y - cross_len), (center_x, center_y + cross_len)],
 fill=(0, 212, 255, 200), width=2)
 draw.ellipse([center_x - 8, center_y - 8, center_x + 8, center_y + 8],
 outline=(255, 255, 255, 220), width=2)

 # Small random "blips" on radar
 random.seed(99)
 for _ in range(8):
 angle = random.uniform(0, np.pi / 2)
 dist = random.uniform(40, radar_radius - 30)
 bx = int(center_x + dist * np.cos(angle))
 by = int(center_y - dist * np.sin(angle))
 # Glow
 for glow_r in range(8, 0, -1):
 alpha = int(180 / glow_r)
 draw.ellipse([bx - glow_r, by - glow_r, bx + glow_r, by + glow_r],
 fill=(0, 255, 136, alpha))
 draw.ellipse([bx - 3, by - 3, bx + 3, by + 3], fill=(0, 255, 136, 255))

 # Load fonts
 try:
 font_top = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 64)
 font_bottom = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 48)
 font_sub = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
 font_prob = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)
 except Exception:
 font_top = ImageFont.load_default()
 font_bottom = font_top
 font_sub = font_top
 font_prob = font_top

 # Text labels
 draw.text((center_x, center_y - radar_radius - 120), "AI-POWERED",
 fill=(255, 255, 255, 255), font=font_top, anchor="mm")
 draw.text((center_x, center_y - radar_radius - 50), "PREDICTIONS",
 fill=(0, 212, 255, 255), font=font_top, anchor="mm")
 draw.text((center_x, center_y - radar_radius + 30),
 "Real-time threat probability scoring",
 fill=(170, 170, 170, 255), font=font_sub, anchor="mm")

 # Probability readout with glow
 glow_img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
 glow_draw = ImageDraw.Draw(glow_img)
 glow_draw.text((W // 2, H - 140), "P = 0.87",
 fill=(0, 255, 136, 100), font=font_prob, anchor="mm")
 glow_img = glow_img.filter(ImageFilter.GaussianBlur(radius=12))
 img = Image.alpha_composite(img, glow_img)
 draw = ImageDraw.Draw(img)

 # Re-draw main probability text crisp on top
 draw.text((W // 2, H - 140), "P = 0.87",
 fill=(0, 255, 136, 255), font=font_prob, anchor="mm")

 # Bottom glow bar
 for y_offset in range(200):
 alpha = int(4 * (1 - y_offset / 200))
 draw.line([(0, H - y_offset), (W, H - y_offset)],
 fill=(0, 212, 255, alpha))

 img = img.convert('RGB')
 img.save('/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/frontend/scene4_probability.png', quality=95)
 print("Saved scene4_probability.png")


if __name__ == '__main__':
 make_scene3()
 make_scene4()
