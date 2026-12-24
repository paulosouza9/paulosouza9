"""Turn a folder of PNG frames into a looping WebP, and its first frame into a still.

    python3 studio/webp.py <frames folder> <out.webp> <still.webp> <width> <height> <fps> [quality]
"""
import sys
from pathlib import Path

from PIL import Image

src, out, still, w, h, fps, *rest = sys.argv[1:]
quality = int(rest[0]) if rest else 78
frames = [Image.open(f).convert("RGB").resize((int(w), int(h)), Image.LANCZOS) for f in sorted(Path(src).glob("*.png"))]
frames[0].save(still, quality=90, method=6)
frames[0].save(out, save_all=True, append_images=frames[1:], duration=round(1000 / float(fps)), loop=0, quality=quality, method=6)
print(out, len(frames), "frames", Path(out).stat().st_size // 1024, "KB")
