"""Builds the project images in assets/ from the raw captures in studio/shots/ (not in git).

    python3 studio/compose.py          needs Pillow

Desktop images are 1692 px wide, twice the width of a README column. Phone images are separate crops.
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
SHOTS, OUT = HERE / "shots", HERE.parent / "assets"
W, PHONE = 1692, 1080


def shot(name):
    return Image.open(SHOTS / f"{name}.png").convert("RGB")


def fit(im, width):
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def save(im, name, quality=86):
    im.save(OUT / f"{name}.webp", quality=quality, method=6)
    print(f"{name}.webp", im.size, (OUT / f"{name}.webp").stat().st_size // 1024, "KB")


def crop(name, width, bottom, css_width):
    """Full-bleed screenshot, cut `bottom` CSS pixels below its top."""
    im = fit(shot(name), width)
    return im.crop((0, 0, width, round(bottom * width / css_width)))


def sheet(name, width, css_width, radius=6):
    """An exercise sheet with its rounded corners cut out, ready to paste on a colour."""
    im = fit(shot(name), width)
    big = Image.new("L", (im.width * 2, im.height * 2))
    ImageDraw.Draw(big).rounded_rectangle((0, 0, *[v - 1 for v in big.size]), radius * 2 * width / css_width, fill=255)
    return im, big.resize(im.size, Image.LANCZOS)


def on(colour, size, art, y):
    field = Image.new("RGB", size, colour)
    field.paste(art[0], ((size[0] - art[0].width) // 2, y), art[1])
    return field


save(crop("mercury-landing", W, 816, 1440), "mercury-landing")
save(crop("mercury-landing-phone", PHONE, 590, 390), "mercury-landing-phone")
save(crop("mercury-dashboard", W, 836, 1440), "mercury-dashboard", 90)
save(crop("mercury-dashboard-phone", PHONE, 636, 390), "mercury-dashboard-phone", 90)

slides = [shot(f"skillmaxx-{i}") for i in (1, 2, 3, 4)]
strip = Image.new("RGB", (W, fit(slides[0], W // 4).height))
for i, s in enumerate(slides):
    strip.paste(fit(s, W // 4), (i * W // 4, 0))
save(strip, "skillmaxx", 90)
pair = Image.new("RGB", (PHONE, fit(slides[0], PHONE // 2).height))
for i, s in enumerate((slides[0], slides[3])):
    pair.paste(fit(s, PHONE // 2), (i * PHONE // 2, 0))
save(pair, "skillmaxx-phone")

art = sheet("practice-construction", 1480, 1120)
save(on("#ffbd2e", (W, art[0].height + 212), art, 106), "practice-construction", 90)
save(on("#ffbd2e", (PHONE, 1176), sheet("practice-construction-phone", 880, 370), 100), "practice-construction-phone", 90)
for name, colour in (("finance", "#85e3b2"), ("mir", "#bcb4ff"), ("medicina", "#76e0cb")):
    save(on(colour, (W // 3, 600), sheet(f"practice-{name}-phone", 460, 370), 52), f"practice-{name}", 90)

save(crop("bubbles-phone", PHONE, 850, 820), "bubbles-phone")
save(crop("glint", W, 1280, 1440), "glint", 88)
save(crop("glint-phone", PHONE, 900, 390), "glint-phone", 88)

# Bubbles: the camera move, smooth while it travels and sparse while it rests, fading into its own start.
rec = SHOTS / "bubbles-rec"
info = json.loads((rec / "t.json").read_text())
times = [t - info["t"][0] for t in info["t"]]
step_in, step_out = info["mark"][0] - info["t"][0], info["mark"][1] - info["t"][0]
files = sorted(rec.glob("*.jpg"))
size = (1200, 750)


def at(t):
    i = min(range(len(times)), key=lambda k: abs(times[k] - t))
    return Image.open(files[i]).convert("RGB").resize(size, Image.LANCZOS)


ticks, t, end = [], max(0, step_in - 0.6), min(times[-1], step_out + 2.4)
while t < end:
    moving = step_in - 0.05 < t < step_in + 1.5 or step_out - 0.05 < t < step_out + 1.5
    d = 1 / 24 if moving else 1 / 8
    ticks.append((t, round(d * 1000)))
    t += d
frames, durations = [at(t) for t, _ in ticks], [d for _, d in ticks]
for i in range(1, 6):
    frames.append(Image.blend(at(ticks[-1][0]), frames[0], i / 6))
    durations.append(50)
durations[0] = 900
save(frames[0], "bubbles-still")
frames[0].save(OUT / "bubbles.webp", save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=70, method=6)
print("bubbles.webp", len(frames), "frames", sum(durations) / 1000, "s", (OUT / "bubbles.webp").stat().st_size // 1024, "KB")
