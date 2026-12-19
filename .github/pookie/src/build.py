"""Builds .github/pookie/template.svg: the static, animated part of the Tiny Pookie card.

The scheduled workflow fills in the stats (see generate.mjs). Usage:
    python build.py <pixelify-sans-variable.woff2> <out-template.svg>
"""
import base64, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from sprites import AWAKE, SLEEP, GLASSES, PALETTE, rects

FONT_SRC, OUT = sys.argv[1], sys.argv[2]
LINES = ["hi, i'm diya virmani"]
ACCENT = "diya virmani"
FS = 20  # bubble font size

# ---------- Font: Pixelify Sans at weight 500, subset to the bubble text ----------
font = TTFont(FONT_SRC)
font = instancer.instantiateVariableFont(font, {"wght": 500})
opts = subset.Options()
opts.flavor = "woff2"
opts.layout_features = []
opts.name_IDs = ["*"]
opts.notdef_outline = True
sub = subset.Subsetter(opts)
sub.populate(text="".join(LINES))
sub.subset(font)
buf = io.BytesIO()
font.flavor = "woff2"
font.save(buf)
FONT_B64 = base64.b64encode(buf.getvalue()).decode()
UPM = font["head"].unitsPerEm
CMAP = font.getBestCmap()
HMTX = font["hmtx"]


def advances(text):
    return [HMTX[CMAP[ord(c)]][0] * FS / UPM for c in text]


# ---------- Timeline (seconds in a 12 s loop) ----------
T = 12.0
def pct(s):
    return f"{s / T * 100:.3f}%"
WAKE, BUBBLE_IN = 2.0, 2.5
LINE_START, CHAR_DT = [2.75], 0.075
GLASSES_IN = 4.6
BLINKS = [(8.5, 8.65), (10.2, 10.35)]
END = 11.2      # bubble and glasses leave
ASLEEP = 11.45  # pet curls back up

# ---------- Geometry ----------
W, H = 840, 320
SX, SY, SW, SH = 28, 56, 460, 236
IX, IY, IW, IH = SX + 6, SY + 6, SW - 12, SH - 12
PX = 8
PET_X, PET_Y = 58, IY + IH - 4 - 20 * PX
BX, BY, BW, BH = 262, 140, 214, 54
TX = BX + 16
LINE_Y = [BY + 34]
TAIL = BY + BH // 2 - 12
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

css, body = [], []


def rect_svg(items):
    return "".join(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}"/>' for x, y, w, h, c in items)


def toggle(name, on_at, off_at, start_on):
    """Discrete visibility keyframes (step-end holds each value until the next keyframe)."""
    a, b = (1, 0) if start_on else (0, 1)
    css.append(f"@keyframes {name}{{0%{{opacity:{a}}}{pct(on_at)}{{opacity:{b}}}{pct(off_at)}{{opacity:{a}}}100%{{opacity:{a}}}}}")


# Screen
body.append(f'<rect x="{SX}" y="{SY}" width="{SW}" height="{SH}" rx="6" fill="#0a1230"/>'
            f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="2" fill="#17275a"/>'
            f'<rect x="{IX}" y="{IY}" width="{IW}" height="{IH}" rx="2" fill="url(#dots)"/>')

# Moon
moon = []
for y in range(11):
    for x in range(11):
        if (x - 5) ** 2 + (y - 5) ** 2 <= 4.9 ** 2 and not (x - 8) ** 2 + (y - 3.5) ** 2 <= 4.1 ** 2:
            moon.append((436 + x * 3, 68 + y * 3, 3, 3, "#ffd796"))
body.append(rect_svg(moon))

# Stars
for x, y, d in [(70, 84, 0), (152, 104, -.8), (214, 76, -1.6), (330, 70, -.4), (392, 84, -2.0), (250, 132, -1.2), (300, 96, -.6)]:
    body.append(f'<g class="star" style="animation-delay:{d}s"><rect x="{x}" y="{y - 3}" width="3" height="9" fill="#ffe7b3"/>'
                f'<rect x="{x - 3}" y="{y}" width="9" height="3" fill="#ffe7b3"/></g>')
css.append("@keyframes twinkle{0%,100%{opacity:.25}50%{opacity:1}}.star{animation:twinkle 2.6s ease-in-out infinite}")


def cloud(x, y):
    c = "#22356f"
    return rect_svg([(x + 12, y, 24, 6, c), (x + 6, y + 6, 42, 6, c), (x, y + 12, 60, 6, c)])


body.append(cloud(60, 118) + cloud(296, 150))

# Floor
body.append(f'<rect x="{IX}" y="{IY + IH - 10}" width="{IW}" height="10" fill="#1f3170"/>'
            f'<rect x="{IX}" y="{IY + IH - 10}" width="{IW}" height="2" fill="#2c4290"/>')

# Sleeping pet and its zzz
body.append(f'<g class="sleep-only nap">{rect_svg(rects(SLEEP, PX, PET_X, PET_Y))}</g>')
body.append(f'<g class="sleep-only nap" fill="#cfd8ff" font-family="{MONO}" font-weight="700">'
            f'<text class="z" x="{PET_X + 190}" y="{PET_Y + 86}" font-size="13">z</text>'
            f'<text class="z z2" x="{PET_X + 204}" y="{PET_Y + 66}" font-size="17">z</text>'
            f'<text class="z z3" x="{PET_X + 222}" y="{PET_Y + 42}" font-size="22">Z</text></g>')
css.append("@keyframes float{0%{opacity:0;transform:translateY(6px)}30%{opacity:1}100%{opacity:0;transform:translateY(-12px)}}"
           ".z{animation:float 2.4s ease-out infinite}.z2{animation-delay:.6s}.z3{animation-delay:1.2s}")
toggle("nap", WAKE, ASLEEP, True)
css.append(f".nap{{animation:nap {T}s step-end infinite}}")

# Awake pet: bounces up when it wakes, glasses drop on later, blinks behind them
lens = [r for r in rects(GLASSES, PX, PET_X, PET_Y) if r[4] != PALETTE['k']]
pupils = [r for r in rects(GLASSES, PX, PET_X, PET_Y) if r[4] == PALETTE['k']]
body.append(f'<g class="awake-only up"><g class="bounce">{rect_svg(rects(AWAKE, PX, PET_X, PET_Y))}'
            f'<g class="specs">{rect_svg(lens)}<g class="eyes">{rect_svg(pupils)}</g></g></g></g>')
toggle("up", WAKE, ASLEEP, False)
css.append(f".up{{animation:up {T}s step-end infinite}}")
css.append(f"@keyframes bounce{{0%,{pct(WAKE)}{{transform:translateY(26px)}}{pct(WAKE + .22)}{{transform:translateY(-12px)}}"
           f"{pct(WAKE + .42)}{{transform:translateY(0)}}{pct(ASLEEP - .25)}{{transform:translateY(0)}}{pct(ASLEEP)},100%{{transform:translateY(26px)}}}}"
           f".bounce{{animation:bounce {T}s ease-out infinite}}")
css.append(f"@keyframes specs{{0%,{pct(GLASSES_IN)}{{opacity:0;transform:translateY(-96px)}}{pct(GLASSES_IN + .02)}{{opacity:1;transform:translateY(-96px)}}"
           f"{pct(GLASSES_IN + .32)}{{transform:translateY(0)}}{pct(GLASSES_IN + .42)}{{transform:translateY(-5px)}}{pct(GLASSES_IN + .52)}{{transform:translateY(0)}}"
           f"{pct(END)}{{opacity:1;transform:translateY(0)}}{pct(END + .2)},100%{{opacity:0;transform:translateY(-30px)}}}}"
           f".specs{{animation:specs {T}s ease-in infinite}}")
blink = "".join(f"{pct(a)}{{opacity:0}}{pct(b)}{{opacity:1}}" for a, b in BLINKS)
css.append(f"@keyframes blink{{0%{{opacity:1}}{blink}100%{{opacity:1}}}}.eyes{{animation:blink {T}s step-end infinite}}")

# Speech bubble with a pixel border and a stepped tail pointing at the pet
ink, paper = "#0d1633", "#fff8ea"
bub = [
    (BX + 3, BY - 3, BW - 6, BH + 6, ink), (BX - 3, BY + 3, BW + 6, BH - 6, ink),
    (BX + 3, BY, BW - 6, BH, paper), (BX, BY + 3, BW, BH - 6, paper),
    (BX - 9, TAIL, 9, 15, ink), (BX - 15, TAIL + 6, 6, 12, ink), (BX - 21, TAIL + 12, 6, 9, ink),
    (BX - 6, TAIL + 3, 9, 9, paper), (BX - 12, TAIL + 9, 6, 6, paper),
]
text_lines, covers = [], []
for i, (line, y) in enumerate(zip(LINES, LINE_Y)):
    adv = advances(line)
    esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace("'", "&#39;")
    if ACCENT in line:
        k = line.index(ACCENT)
        content = esc(line[:k]) + '<tspan fill="#c8551f">' + esc(ACCENT) + "</tspan>" + esc(line[k + len(ACCENT):])
    else:
        content = esc(line)
    text_lines.append(f'<text x="{TX}" y="{y}">{content}</text>')
    # The cover jumps right one glyph at a time, revealing the line like it is being typed.
    x, frames = 0.0, ["0%{transform:translateX(0)}"]
    for n, a in enumerate(adv):
        x += a
        frames.append(f"{pct(LINE_START[i] + n * CHAR_DT)}{{transform:translateX({x:.1f}px)}}")
    frames.append(f"{pct(END + .3)}{{transform:translateX(0)}}100%{{transform:translateX(0)}}")
    css.append(f"@keyframes type{i}{{{''.join(frames)}}}.type{i}{{animation:type{i} {T}s step-end infinite}}")
    covers.append(f'<rect class="type{i}" x="{TX - 1}" y="{y - FS + 2}" width="{BW - 20}" height="{FS + 6}" fill="{paper}"/>')
body.append(f'<g class="awake-only bubble"><g class="pop">{rect_svg(bub)}'
            f'<g font-family="Pookie" font-size="{FS}" fill="{ink}" style="font-kerning:none">{"".join(text_lines)}</g>'
            f'<g clip-path="url(#bubbleClip)">{"".join(covers)}</g></g></g>')
css.append(f"@keyframes pop{{0%,{pct(BUBBLE_IN)}{{opacity:0;transform:scale(.6)}}{pct(BUBBLE_IN + .14)}{{opacity:1;transform:scale(1.05)}}"
           f"{pct(BUBBLE_IN + .26)}{{transform:scale(1)}}{pct(END)}{{opacity:1;transform:scale(1)}}{pct(END + .18)},100%{{opacity:0;transform:scale(.9)}}}}"
           f".pop{{animation:pop {T}s ease-out infinite;transform-box:fill-box;transform-origin:0% 60%}}")

# Mood value switches with the pet's state while it is awake
toggle("moodnap", WAKE, ASLEEP, True)
toggle("moodup", WAKE, ASLEEP, False)
css.append(f".mood-nap{{animation:moodnap {T}s step-end infinite}}.mood-up{{animation:moodup {T}s step-end infinite}}")

# A napping pet (no recent commits) skips the wake-up entirely.
css.append(".sleepy .awake-only{display:none}.sleepy .sleep-only,.sleepy .mood-nap{animation:none;opacity:1}"
           ".awake .mood-up{opacity:0}.sleepy .mood-up{display:none}")
css.append("@media (prefers-reduced-motion:reduce){.awake .nap,.awake .mood-nap,.z,.star{animation:none;opacity:0}"
           ".awake .up,.awake .bounce,.awake .specs,.awake .pop,.awake .mood-up{animation:none;opacity:1;transform:none}"
           "[class^=type]{animation:none;transform:translateX(400px)}.z,.star{opacity:1}}")

defs = (f'<defs><pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><rect x="5" y="5" width="2" height="2" fill="#22336b"/></pattern>'
        f'<clipPath id="bubbleClip"><rect x="{BX}" y="{BY}" width="{BW}" height="{BH}"/></clipPath></defs>')
style = (f'<style>@font-face{{font-family:Pookie;src:url(data:font/woff2;base64,{FONT_B64}) format("woff2")}}'
         + "".join(css) + "</style>")

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" shape-rendering="crispEdges" class="{{{{MODE}}}}" role="img" aria-labelledby="t d">
<title id="t">Tiny Pookie</title>
<desc id="d">A pixel cat that lives on Diya's GitHub commits. It wakes up, says hi, i'm diya virmani, and puts on its glasses.</desc>
{style}{defs}
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="16" fill="#0b1430" stroke="#1f2c57"/>
<text x="{SX + 2}" y="38" font-family="{MONO}" font-size="11.5" letter-spacing="3" fill="#ffc674">TINY POOKIE</text>
{"".join(body)}
<!--STATS-->
</svg>
'''
open(OUT, "w").write(svg)
print("template", OUT, len(svg), "bytes; font", len(FONT_B64), "b64 chars")
for line in LINES:
    print(f"{line!r}: {sum(advances(line)):.1f}px of {BW - 32}px")
