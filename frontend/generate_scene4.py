from PIL import Image, ImageDraw, ImageFont
import math

W, H = 1920, 1080
img = Image.new('RGBA', (W, H), (0,0,0,255))
draw = ImageDraw.Draw(img)

# gradient background
for y in range(H):
 t = y / H
 r = int(10 * (1-t) + 0 * t)
 g = int(14 * (1-t) + 5 * t)
 b = int(39 * (1-t) + 20 * t)
 draw.line([(0,y),(W,y)], fill=(r,g,b))

# radar circles
cx, cy = W//2, H//2 + 100
for radius in [100, 180, 260]:
 draw.ellipse([cx-radius, cy-radius, cx+radius, cy+radius], outline=(0,212,255,38), width=2)

# radar sweep arc
for angle_deg in range(0, 120, 2):
 angle = math.radians(angle_deg)
 x1 = cx + int(170 * math.cos(angle - 0.3))
 y1 = cy + int(170 * math.sin(angle - 0.3))
 x2 = cx + int(260 * math.cos(angle - 0.3))
 y2 = cy + int(260 * math.sin(angle - 0.3))
 alpha = int(80 * (1 - angle_deg/120))
 draw.line([(x1,y1),(x2,y2)], fill=(0,212,255,alpha), width=3)

# center dot
draw.ellipse([cx-8, cy-8, cx+8, cy+8], fill=(0,212,255))

# text
try:
 f80 = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 80)
 f48 = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40)
 f100 = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 100)
except:
 f80 = f48 = f100 = ImageFont.load_default()

draw.text((W//2, 350), "AI-POWERED", fill="white", font=f80, anchor="mm")
draw.text((W//2, 450), "PREDICTIONS", fill=(0,212,255), font=f80, anchor="mm")
draw.text((W//2, 550), "Real-time threat probability scoring", fill=(170,170,170), font=f48, anchor="mm")
draw.text((1300, 200), "P = 0.87", fill=(0,255,136), font=f100)

# scan lines
for y in range(0, H, 3):
 draw.line([(0,y),(W,y)], fill=(0,0,0,13))

# random data dots
import random
random.seed(42)
for _ in range(50):
 x = cx + random.randint(-300, 300)
 y = cy + random.randint(-200, 200)
 draw.ellipse([x-2,y-2,x+2,y+2], fill=(0,212,255,100))

# convert to RGB
final = Image.new('RGB', (W, H))
final.paste(img, mask=img.split()[3])
output_path = '/Users/soumyachakraborty/Documents/04-Hackathons/SIH 153/frontend/scene4_probability.png'
final.save(output_path, quality=95)
import os
size_kb = os.path.getsize(output_path) / 1024
print(f"Saved scene4_probability.png ({size_kb:.1f} KB)")
