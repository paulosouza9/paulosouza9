"""Draws the vector tiles of the header: A (price chart), U (XP glass), L (floor plan) and the full stop (Glint).

    python3 studio/letters-svg.py <a bold font with Latin digits>

Everything is a path with CSS animation, so each file is a few KB. Text becomes outlines.
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / "assets/hero"
font = TTFont(sys.argv[1])
glyphs, cmap, upm = font.getGlyphSet(), font.getBestCmap(), font["head"].unitsPerEm


def text(s, x, y, size, anchor="middle"):
    k = size / upm
    width = sum(glyphs[cmap[ord(c)]].width for c in s) * k
    x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
    for c in s:
        g = glyphs[cmap[ord(c)]]
        g.draw(TransformPen(pen, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return pen.getCommands()


def svg(name, title, bg, css, body):
    still = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" role="img"><title>{title}</title>'
        f'<style>{css}{still}</style><path fill="{bg}" d="M0 0h200v200H0z"/>{body}</svg>\n'
    )


# A: nine candles climb to a high and come back; the price line is the crossbar.
css = (
    ".c{transform-box:fill-box;animation:tick 3.4s ease-in-out infinite}"
    "@keyframes tick{0%,100%{transform:scaleY(1)}35%{transform:scaleY(.8)}70%{transform:scaleY(1.07)}}"
    ".up{transform-origin:50% 100%}.dn{transform-origin:50% 0}"
    ".p{animation:price 6.8s ease-in-out infinite}@keyframes price{0%,100%{transform:translateY(0)}40%{transform:translateY(-3px)}75%{transform:translateY(4px)}}"
    ".d{stroke-dasharray:3 5;animation:run 1.6s linear infinite}@keyframes run{to{stroke-dashoffset:-8}}"
)
body = ""
for i in range(9):
    k = i if i < 5 else 8 - i
    x, y, up = 28 + i * 18, 150 - k * 27, i < 5
    h = 42 if i != 4 else 38
    delay = f'style="animation-delay:-{(i * 1.27) % 3.4:.2f}s"'
    fill = 'fill="#fff"' if up else 'fill="#0d0d0f" stroke="#fff" stroke-width="2.6"'
    inset = 0 if up else 1.3
    body += f'<path stroke="#fff" stroke-width="2.4" d="M{x} {y - h / 2 - 10:g}v{h + 20}"/>'
    body += f'<rect class="c {"up" if up else "dn"}" {delay} x="{x - 6.5 + inset:g}" y="{y - h / 2 + inset:g}" width="{13 - 2 * inset:g}" height="{h - 2 * inset:g}" {fill}/>'
bar = '<g class="p"><path class="d" fill="none" stroke="#8d8d94" stroke-width="2" d="M0 122h200"/><path fill="#fff" d="M62 116.5h76v11h-76z"/></g>'
svg("a.svg", "A, drawn as a price chart", "#0d0d0f", css, bar + body)

# U: a glass that fills one lesson at a time, then bursts and starts again.
U = "M34 28h44v72a22 22 0 0 0 44 0V28h44v72a66 66 0 0 1-132 0z"
wave = "M-200 0" + "q25 -9 50 0t50 0" * 6 + "V190H-200z"
css = (
    ".l{animation:fill 7s infinite}.w{animation:wave 1.5s linear infinite}@keyframes wave{to{transform:translateX(100px)}}"
    "@keyframes fill{0%{transform:translateY(142px);animation-timing-function:cubic-bezier(.3,1.5,.5,1)}"
    "14%,20%{transform:translateY(112px);animation-timing-function:cubic-bezier(.3,1.5,.5,1)}"
    "32%,38%{transform:translateY(80px);animation-timing-function:cubic-bezier(.3,1.5,.5,1)}"
    "50%,56%{transform:translateY(50px);animation-timing-function:cubic-bezier(.3,1.3,.5,1)}"
    "66%,90%{transform:translateY(14px);animation-timing-function:cubic-bezier(.7,0,.3,1)}100%{transform:translateY(142px)}}"
    ".s{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop 7s cubic-bezier(.1,.8,.3,1) infinite}"
    "@keyframes pop{0%,63%{opacity:0;transform:translate(0,0) rotate(0)}64%,82%{opacity:1}88%,100%{opacity:0;transform:translate(var(--x),var(--y)) rotate(180deg)}}"
    "@media (prefers-reduced-motion:reduce){.l{transform:translateY(50px)}}"
)
sparks = "".join(
    f'<path class="s" style="--x:{dx}px;--y:{dy}px" fill="{c}" d="M{x} {y}h{r}v{r}h-{r}z"/>'
    for x, y, dx, dy, r, c in [
        (44, 32, -26, -22, 10, "#ffd23f"), (62, 30, 14, -22, 8, "#fff"), (38, 40, -26, 14, 8, "#fff"),
        (128, 30, -20, -20, 8, "#fff"), (146, 32, 24, -24, 10, "#ffd23f"), (154, 40, 26, 16, 8, "#fff"),
    ]
)
svg(
    "u.svg", "U, a glass filling with experience points", "#f2186e", css,
    f'<clipPath id="u"><path d="{U}"/></clipPath>{sparks}<path fill="#0b0b10" d="{U}"/>'
    f'<g clip-path="url(#u)"><g class="l"><path class="w" fill="#ffd23f" d="{wave}"/></g></g>',
)

# L: a flat with an L-shaped plan. The plan keeps its true shape; walls rise up and to the right.
SX, SY, INK = 0.50, -0.86, "#172223"
parts = []


def box(x0, y0, x1, y1, h, top="#fff", front="#dfe5e4", side="#b9c4c3", z=0, over=0):
    a, b, c, d = z * SX, z * SY, h * SX, h * SY
    face = lambda pts, f: f'<path fill="{f}" d="M' + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + 'z"/>'
    f = face([(x0 + a, y1 + b), (x1 + a, y1 + b), (x1 + a + c, y1 + b + d), (x0 + a + c, y1 + b + d)], front)
    s = face([(x0 + a, y0 + b), (x0 + a, y1 + b), (x0 + a + c, y1 + b + d), (x0 + a + c, y0 + b + d)], side)
    t = face([(x0 + a + c, y0 + b + d), (x1 + a + c, y0 + b + d), (x1 + a + c, y1 + b + d), (x0 + a + c, y1 + b + d)], top)
    parts.append((over or y1, -x0, f"<g>{s}{f}{t}</g>"))  # `over`: paint order for things lying on others


X0, X1, X2, Y0, Y1, Y2, W, H = 40, 96, 152, 36, 118, 172, 5, 17
box(X0, Y0, X1, Y0 + W, H)                      # back wall
box(X1 - W, Y0 + W, X1, Y1, H)                  # right wall of the tall room
box(X1 - W, Y1, X2, Y1 + W, H)                  # back wall of the long room
box(X2 - W, Y1 + W, X2, Y2 - W, H)              # right end
box(X0, Y0 + W, X0 + W, Y2 - W, H)              # left wall
box(X0 + W, 96, X0 + 17, 96 + W, H)             # stub between the rooms
box(X0, Y2 - W, X0 + 22, Y2, 7)                 # front wall, cut low, with a door
box(X0 + 44, Y2 - W, X2, Y2, 7)
box(56, 48, 82, 78, 6, "#fff", "#e8ecec", "#c9d2d1")             # bed
box(60, 50, 78, 56, 2, "#fff", "#dfe5e4", "#b9c4c3", z=6, over=78.1)
box(56, 61, 82, 78, 2, "#0a6feb", "#0859bc", "#07489a", z=6, over=78.2)
box(104, 130, 138, 139, 11, "#f2186e", "#c40f56", "#a00c46")      # sofa
box(104, 139, 138, 147, 5, "#ff5c98", "#d92a6c", "#b41b56")
box(112, 153, 130, 160, 4, "#fff", "#dfe5e4", "#b9c4c3")          # table
box(52, 128, 62, 146, 8, "#fff", "#dfe5e4", "#b9c4c3")            # kitchen
floor = f"M{X0} {Y0}H{X1}V{Y1}H{X2}V{Y2}H{X0}z"
planks = "".join(f"M{X0} {y}H{X1 if y < Y1 else X2}" for y in range(Y0 + 9, Y2, 9))
css = (
    ".r{stroke-dasharray:140;animation:draw 6s cubic-bezier(.65,0,.35,1) infinite}@keyframes draw{0%{stroke-dashoffset:140}22%,86%{stroke-dashoffset:0}100%{stroke-dashoffset:-140}}"
    ".n{animation:num 6s infinite}@keyframes num{0%,12%{opacity:0}22%,86%{opacity:1}94%,100%{opacity:0}}"
    ".door{transform-origin:84px 170px;animation:door 6s cubic-bezier(.65,0,.35,1) infinite}@keyframes door{0%,24%,92%,100%{transform:rotate(0)}40%,76%{transform:rotate(68deg)}}"
)
body = (
    f'<path fill="#fff" stroke="{INK}" stroke-width="1.6" d="{floor}"/><path fill="none" stroke="#d5dcdb" stroke-width=".8" d="{planks}"/>'
    f'<path class="door" fill="none" stroke="{INK}" stroke-width="2.4" d="M84 170H63"/>'
    f'<g stroke="{INK}" stroke-width="1.3" stroke-linejoin="round">{"".join(p for *_, p in sorted(parts, key=lambda q: q[:2]))}</g>'
    f'<g fill="none" stroke="{INK}" stroke-width="1.8"><path class="r" d="M27 {Y0}V{Y2}"/><path class="r" d="M{X0} 185H{X2}"/>'
    f'<path class="n" d="M22 {Y0 + 5}l10 -10M22 {Y2 + 5}l10 -10M{X0 - 5} 190l10 -10M{X2 - 5} 190l10 -10"/></g>'
    f'<g class="n" fill="{INK}"><path fill="#ffbd2e" d="M82 178h30v14H82zM19 90h16v30H19z"/><path d="{text("6 m", 97, 190, 13)}"/>'
    f'<path transform="rotate(-90 27 105)" d="{text("7 m", 27, 109.5, 13)}"/></g>'
)
svg("l.svg", "L, the floor plan of a flat", "#ffbd2e", css, body)
# The full stop: Glint's orb. It looks along the letters, blinks and hops.
stops = lambda *cs: "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in cs)
css = (
    ".b{transform-origin:100px 172px;animation:hop 8s cubic-bezier(.45,0,.55,1) infinite}"
    "@keyframes hop{0%,62%,78%,100%{transform:none}65%{transform:scale(1.07,.92)}69%{transform:translateY(-22px) scale(.97,1.04)}73%{transform:scale(1.06,.94)}}"
    ".e{animation:look 8s cubic-bezier(.65,0,.35,1) infinite}"
    "@keyframes look{0%,14%{transform:translate(-15px,-3px)}18%,30%{transform:translate(-15px,8px)}34%,46%{transform:translate(-4px,-9px)}50%,60%{transform:translate(9px,0)}66%,78%{transform:translate(0,2px)}84%,100%{transform:translate(-15px,-3px)}}"
    ".k{transform-box:fill-box;transform-origin:center;animation:blink 4s infinite}@keyframes blink{0%,40%,46%,88%,94%,100%{transform:none}43%,91%{transform:scaleY(.08)}}"
    "@media (prefers-reduced-motion:reduce){.e{transform:translate(-12px,-2px)}}"
)
svg(
    "glint.svg", "A full stop with two eyes: Glint", "#10152b", css,
    f'<defs><radialGradient id="g" cx=".4" cy=".34" r=".7">{stops((0, "#fff", 1), (0.45, "#e3ecff", 1), (1, "#a9c0fa", 1))}</radialGradient>'
    f'<radialGradient id="p" cx=".62" cy=".92" r=".5">{stops((0, "#ffb894", 0.95), (1, "#ffb894", 0))}</radialGradient>'
    f'<radialGradient id="v" cx=".22" cy=".62" r=".42">{stops((0, "#7d8ff6", 0.8), (1, "#7d8ff6", 0))}</radialGradient>'
    f'<linearGradient id="r" x1="0" y1="1" x2="1" y2="0">{stops((0, "#ffc58c", 1), (0.45, "#eebffd", 1), (1, "#1f9bff", 1))}</linearGradient></defs>'
    '<g class="b"><g fill="url(#g)"><circle cx="100" cy="110" r="62"/></g><circle cx="100" cy="110" r="62" fill="url(#v)"/><circle cx="100" cy="110" r="62" fill="url(#p)"/>'
    '<circle cx="100" cy="110" r="59" fill="none" stroke="url(#r)" stroke-width="6"/><ellipse cx="78" cy="75" rx="21" ry="9.5" fill="#fff" opacity=".85" transform="rotate(-24 78 75)"/>'
    '<g class="e"><g class="k"><path fill="#10152b" d="M83 95a6.5 6.5 0 0 1 13 0v20a6.5 6.5 0 0 1-13 0zM107 95a6.5 6.5 0 0 1 13 0v20a6.5 6.5 0 0 1-13 0z"/>'
    '<g fill="#fff"><circle cx="87.5" cy="95" r="2.5"/><circle cx="111.5" cy="95" r="2.5"/></g></g></g></g>',
)
print({p.name: p.stat().st_size for p in OUT.glob("*.svg")})
