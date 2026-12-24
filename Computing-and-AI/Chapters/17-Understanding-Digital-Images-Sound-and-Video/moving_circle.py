from pathlib import Path
from PIL import Image, ImageDraw

folder = Path("frames")
folder.mkdir(exist_ok=True)
for i in range(60):
    image = Image.new("RGB", (640, 360), "#f8f4ec")
    draw = ImageDraw.Draw(image)
    x = 60 + 520 * i / 59
    draw.ellipse((x-30, 150, x+30, 210), fill="#793022")
    image.save(folder / f"frame_{i:03d}.png")
print("Prepared 60 frames at 30 fps = 2 seconds")
