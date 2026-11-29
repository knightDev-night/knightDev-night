"""Generate assets/night-scene.svg, the animated header for the profile README.

Story (one 24s loop):
  1. A chainmail knight fights bugs crawling in from every side.
  2. More bugs arrive -> the knight transforms into an AI bot and zaps them with lasers.
  3. A swarm arrives -> dark mode switches on, the bugs freeze, the bot blows them all up.
  4. The knight takes a rest, then tells a joke.

Run:  python tools/make_scene.py
GitHub renders SVG <img> tags without JavaScript, so everything here is CSS animation.
"""
import math
import random
from pathlib import Path

W, H = 1000, 460
T = 24  # seconds per loop
CX, GROUND = 500, 290  # screen center x, ground line inside the screen
BOT = (500, 245)  # AI bot center
SCREEN = (305, 45, 390, 270)  # x, y, w, h

css: list[str] = []
random.seed(7)


def kf(name, frames, timing="linear", dur=T, extra=""):
    """Add a keyframes rule + class. frames: list of (percent, css declarations)."""
    body = "".join(f"{p:.2f}%{{{d}}}" for p, d in frames)
    css.append(f"@keyframes {name}{{{body}}}")
    css.append(f".{name}{{animation:{name} {dur}s {timing} infinite;{extra}}}")


def vis(name, points):
    """Opacity timeline. points: list of (percent, opacity)."""
    kf(name, [(p, f"opacity:{o}") for p, o in points])


def tr(x, y, rot=0, s=1):
    return f"transform:translate({x:.1f}px,{y:.1f}px) rotate({rot:.1f}deg) scale({s})"


# ---------------------------------------------------------------- sky
stars = []
for i in range(90):
    x, y = random.uniform(0, W), random.uniform(0, 380)
    r = random.choice([0.6, 0.8, 1, 1.2, 1.6])
    d = random.uniform(2, 5)
    delay = -random.uniform(0, 5)
    stars.append(
        f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#fff" class="tw" '
        f'style="animation-duration:{d:.1f}s;animation-delay:{delay:.1f}s"/>'
    )
css.append("@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.tw{animation:tw 3s ease-in-out infinite}")
css.append("@keyframes glow{0%,100%{opacity:.55}50%{opacity:.9}}.glow{animation:glow 5s ease-in-out infinite}")
css.append("@keyframes mglow{0%,100%{opacity:.35}50%{opacity:.6}}.mglow{animation:mglow 4s ease-in-out infinite}")
kf("shoot", [(0, "transform:translate(0,0);opacity:0"), (2, "opacity:1"),
             (6, "transform:translate(-260px,130px);opacity:0"), (100, "transform:translate(-260px,130px);opacity:0")],
   dur=11, timing="ease-out")
kf("shoot2", [(0, "transform:translate(0,0);opacity:0"), (2, "opacity:1"),
              (7, "transform:translate(-220px,110px);opacity:0"), (100, "transform:translate(-220px,110px);opacity:0")],
   dur=17, timing="ease-out", extra="animation-delay:-6s")

# ---------------------------------------------------------------- bugs
bugs, bursts, lasers = [], [], []


def add_bug(sx, sy, ex, ey, start, end, die=None, pop=True):
    """A bug walks from (sx,sy) to (ex,ey) between start% and end%, then pops at die%."""
    i = len(bugs)
    die = end if die is None else die
    rot = math.degrees(math.atan2(ey - sy, ex - sx))
    frames = [(0, tr(sx, sy, rot)), (start, tr(sx, sy, rot)), (end, tr(ex, ey, rot))]
    if die > end:
        frames += [(die - 0.6, tr(ex + 1.5, ey, rot)), (die - 0.3, tr(ex - 1.5, ey, rot))]
    frames += [(die, tr(ex, ey, rot)), (die + 0.4, tr(ex, ey, rot, 0)), (100, tr(ex, ey, rot, 0))]
    kf(f"b{i}", frames)
    bugs.append(f'<g class="b{i}"><use href="#bug"/></g>')
    if pop:
        kf(f"p{i}", [(0, f"{tr(ex, ey, 0, 0)};opacity:0"), (die - 0.05, f"{tr(ex, ey, 0, 0)};opacity:0"),
                     (die, f"{tr(ex, ey, 0, .3)};opacity:1"),
                     (die + 2, f"{tr(ex, ey, 0, 1.4)};opacity:0"), (100, f"{tr(ex, ey, 0, 0)};opacity:0")])
        bursts.append(f'<g class="p{i}"><use href="#burst"/></g>')
    return i


# Phase 1 (0-24%): knight + sword
p1 = [((250, 283), (458, 283)), ((750, 283), (542, 283)), ((390, 20), (470, 238)),
      ((620, 20), (532, 238)), ((250, 200), (462, 262)), ((750, 210), (540, 262))]
for k, ((sx, sy), (ex, ey)) in enumerate(p1):
    s = 0.5 + k * 3.6
    add_bug(sx, sy, ex, ey, s, s + 3.4)

# Phase 2 (27-50%): AI bot + lasers
for k, a in enumerate([180, 0, 210, -30, 160, 20, 235, -55]):
    r = math.radians(a)
    ex, ey = BOT[0] + 135 * math.cos(r), BOT[1] + 135 * math.sin(r)
    ex, ey = ex, min(ey, 284)
    sx, sy = BOT[0] + 420 * math.cos(r), BOT[1] + 420 * math.sin(r)
    s = 27.5 + k * 2.6
    e = s + 3.4
    add_bug(sx, sy, ex, ey, s, e)
    eye = (BOT[0] - 9 if ex < BOT[0] else BOT[0] + 9, BOT[1] - 21)
    n = len(lasers)
    vis(f"l{n}", [(0, 0), (e - 0.9, 0), (e - 0.8, 1), (e, 1), (e + 0.2, 0), (100, 0)])
    lasers.append(f'<line class="l{n}" x1="{eye[0]}" y1="{eye[1]}" x2="{ex:.0f}" y2="{ey:.0f}" '
                  f'stroke="url(#laser)" stroke-width="3" stroke-linecap="round" filter="url(#soft)"/>')

# Phase 3 (49-58%): the swarm, frozen by dark mode, then blown up
for k in range(18):
    a = math.radians(k * 20 + random.uniform(-6, 6))
    rr = random.uniform(95, 150)
    ex, ey = BOT[0] + rr * math.cos(a), min(BOT[1] + rr * 0.8 * math.sin(a), 286)
    sx, sy = BOT[0] + 430 * math.cos(a), BOT[1] + 430 * math.sin(a)
    s = 48.5 + k * 0.22
    add_bug(sx, sy, ex, ey, s, s + 4, die=57.6 + random.uniform(0, 0.8))

# ---------------------------------------------------------------- phase visibility
vis("knight", [(0, 1), (24.3, 1), (24.6, 0), (99.4, 0), (99.8, 1), (100, 1)])
vis("bot", [(0, 0), (25.4, 0), (26, 1), (60.6, 1), (61, 0), (100, 0)])
vis("rest", [(0, 0), (61, 0), (61.6, 1), (99.2, 1), (99.6, 0), (100, 0)])
vis("zzz", [(0, 0), (63, 0), (64, 1), (78, 1), (79, 0), (100, 0)])
vis("dark", [(0, 0), (52.8, 0), (53.6, 1), (98, 1), (99.6, 0), (100, 0)])
vis("dmtext", [(0, 0), (53, 0), (53.6, 1), (56.8, 1), (57.4, 0), (100, 0)])
vis("j1", [(0, 0), (79.5, 0), (80.5, 1), (98, 1), (98.8, 0), (100, 0)])
vis("j2", [(0, 0), (86.5, 0), (87.5, 1), (98, 1), (98.8, 0), (100, 0)])
vis("ok", [(0, 0), (61.6, 0), (62.6, 1), (78.5, 1), (79.3, 0), (100, 0)])
kf("flash", [(0, "transform:translate(500px,250px) scale(0);opacity:0"),
             (24, "transform:translate(500px,250px) scale(.1);opacity:1"),
             (26.5, "transform:translate(500px,250px) scale(3.2);opacity:0"),
             (100, "transform:translate(500px,250px) scale(0);opacity:0")])
kf("boom", [(0, "transform:translate(500px,245px) scale(0);opacity:0"),
            (57.3, "transform:translate(500px,245px) scale(.1);opacity:1"),
            (60.5, "transform:translate(500px,245px) scale(2.6);opacity:0"),
            (100, "transform:translate(500px,245px) scale(0);opacity:0")], timing="ease-out")
kf("ring", [(0, "transform:translate(500px,245px) scale(0);opacity:0"),
            (57.3, "transform:translate(500px,245px) scale(.1);opacity:1"),
            (61, "transform:translate(500px,245px) scale(4);opacity:0"),
            (100, "transform:translate(500px,245px) scale(0);opacity:0")], timing="ease-out")
kf("charge", [(0, "transform:scale(1);opacity:.7"), (53.5, "transform:scale(1);opacity:.7"),
              (57, "transform:scale(3);opacity:1"), (57.6, "transform:scale(1);opacity:.7"),
              (100, "transform:scale(1);opacity:.7")], extra="transform-box:fill-box;transform-origin:center")
kf("knob", [(0, "transform:translateX(0)"), (52.8, "transform:translateX(0)"),
            (53.6, "transform:translateX(20px)"), (98, "transform:translateX(20px)"),
            (99.6, "transform:translateX(0)"), (100, "transform:translateX(0)")])
kf("pill", [(0, "fill:#fbbf24"), (52.8, "fill:#fbbf24"), (53.6, "fill:#6d28d9"),
            (98, "fill:#6d28d9"), (99.6, "fill:#fbbf24"), (100, "fill:#fbbf24")])

status = [
    (0, 24.3, "&gt; knight.exe  // squashing bugs...", "#0f172a"),
    (24.6, 48.3, "&gt; too many bugs! upgrading to AI mode", "#0f172a"),
    (48.5, 53.2, "&gt; WARNING: bug swarm incoming!", "#dc2626"),
    (53.5, 61.2, "&gt; dark mode: ON  // bugs hate the dark", "#c4b5fd"),
    (61.5, 79.2, "&gt; 0 bugs left. taking a rest...", "#86efac"),
    (79.5, 99.4, "&gt; joke.tell()", "#c4b5fd"),
]
status_svg = []
for n, (a, b, text, color) in enumerate(status):
    pts = [(0, 1 if a == 0 else 0)]
    if a > 0:
        pts += [(a, 0), (a + 0.3, 1)]
    pts += [(b, 1), (b + 0.3, 0), (100, 0)]
    vis(f"s{n}", pts)
    status_svg.append(f'<text class="s{n}" x="318" y="64" fill="{color}">{text}</text>')

# small loops (run all the time; parents control visibility)
css.append("@keyframes swing{0%{transform:rotate(-35deg)}100%{transform:rotate(75deg)}}"
           ".swing{animation:swing .45s ease-in-out infinite alternate;transform-origin:16px -28px}")
css.append("@keyframes hop{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
           ".hop{animation:hop .9s ease-in-out infinite}")
css.append("@keyframes hover{0%,100%{transform:translateY(0)}50%{transform:translateY(-7px)}}"
           ".hover{animation:hover 1.6s ease-in-out infinite}")
css.append("@keyframes jet{0%,100%{opacity:.5;transform:scaleY(.8)}50%{opacity:1;transform:scaleY(1.2)}}"
           ".jet{animation:jet .25s linear infinite;transform-box:fill-box;transform-origin:top}")
css.append("@keyframes legs{0%{transform:rotate(-12deg)}100%{transform:rotate(12deg)}}"
           ".legs{animation:legs .18s linear infinite alternate;transform-box:fill-box;transform-origin:center}")
css.append("@keyframes ant{0%,100%{fill:#22d3ee}50%{fill:#a78bfa}}.ant{animation:ant 1s linear infinite}")
css.append("@keyframes z{0%{transform:translate(0,0);opacity:0}20%{opacity:1}100%{transform:translate(18px,-38px);opacity:0}}"
           ".z{animation:z 3s ease-out infinite}")
css.append("@keyframes steam{0%{transform:translateY(0);opacity:0}30%{opacity:.8}100%{transform:translateY(-14px);opacity:0}}"
           ".steam{animation:steam 2.2s ease-out infinite}")
css.append("@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(1.5px)}}"
           ".breathe{animation:breathe 3s ease-in-out infinite}")

# ---------------------------------------------------------------- shapes
KNIGHT_UPPER = """
  <path d="M-4,-66 C-2,-84 18,-84 22,-70 C14,-76 6,-74 2,-66 Z" fill="#ef4444"/>
  <rect x="-15" y="-40" width="30" height="24" rx="7" fill="#64748b"/>
  <rect x="-15" y="-40" width="30" height="24" rx="7" fill="url(#mail)"/>
  <rect x="-7" y="-38" width="14" height="21" rx="3" fill="#2563eb"/>
  <path d="M0,-35 v14 M-4,-29 h8" stroke="#fbbf24" stroke-width="2" stroke-linecap="round"/>
  <rect x="-15" y="-19" width="30" height="4" rx="1.5" fill="#78350f"/>
  <rect x="-16" y="-69" width="32" height="31" rx="13" fill="#e2e8f0" stroke="#94a3b8" stroke-width="1.5"/>
  <rect x="-11.5" y="-57" width="23" height="8" rx="4" fill="#0f172a"/>
  <path d="M-29,-38 h17 v10 q0,10 -8.5,14 q-8.5,-4 -8.5,-14 z" fill="#1d4ed8" stroke="#fbbf24" stroke-width="1.6"/>
  <path d="M-20.5,-34 l2.6,5 l-2.6,5 l-2.6,-5 z" fill="#fbbf24"/>
"""
SWORD = """
  <rect x="14.5" y="-64" width="3.4" height="32" rx="1.5" fill="#e2e8f0" stroke="#94a3b8" stroke-width=".6"/>
  <rect x="9.5" y="-33" width="13" height="3.2" rx="1.5" fill="#f59e0b"/>
  <rect x="14.8" y="-30" width="2.6" height="6" fill="#78350f"/>
"""

defs = f"""
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#020617"/><stop offset=".55" stop-color="#0b1440"/><stop offset="1" stop-color="#1e1b4b"/>
  </linearGradient>
  <radialGradient id="moonFill" cx=".4" cy=".35" r=".7">
    <stop offset="0" stop-color="#ffffff"/><stop offset=".7" stop-color="#f1f5f9"/><stop offset="1" stop-color="#cbd5e1"/>
  </radialGradient>
  <radialGradient id="moonGlow"><stop offset="0" stop-color="#f8fafc" stop-opacity=".9"/>
    <stop offset=".35" stop-color="#e0e7ff" stop-opacity=".35"/><stop offset="1" stop-color="#e0e7ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="lightScreen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#f0f9ff"/><stop offset="1" stop-color="#bae6fd"/>
  </linearGradient>
  <linearGradient id="darkScreen" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="#1e1b4b"/>
  </linearGradient>
  <linearGradient id="laser" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset="1" stop-color="#e879f9"/></linearGradient>
  <linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <radialGradient id="fire"><stop offset="0" stop-color="#fff7ed"/><stop offset=".35" stop-color="#fde047"/>
    <stop offset=".7" stop-color="#f97316"/><stop offset="1" stop-color="#ef4444" stop-opacity="0"/></radialGradient>
  <pattern id="mail" width="4" height="4" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.4" fill="none" stroke="#cbd5e1" stroke-width=".7"/></pattern>
  <pattern id="grid" width="26" height="26" patternUnits="userSpaceOnUse">
    <path d="M26,0 H0 V26" fill="none" stroke="#0ea5e9" stroke-opacity=".12"/></pattern>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="screen"><rect x="{SCREEN[0]}" y="{SCREEN[1]}" width="{SCREEN[2]}" height="{SCREEN[3]}" rx="6"/></clipPath>

  <g id="bug">
    <g class="legs" stroke="#1f2937" stroke-width="1.6" stroke-linecap="round">
      <path d="M-5,-6 l-2,-6 M1,-7 l1,-6 M6,-6 l3,-5 M-5,6 l-2,6 M1,7 l1,6 M6,6 l3,5"/>
    </g>
    <ellipse rx="10" ry="7.5" fill="#dc2626"/>
    <path d="M-10,0 H8" stroke="#7f1d1d" stroke-width="1.2"/>
    <circle cx="-3" cy="-3.5" r="1.6" fill="#1f2937"/><circle cx="-4" cy="3.5" r="1.6" fill="#1f2937"/>
    <circle cx="3" cy="3" r="1.3" fill="#1f2937"/>
    <circle cx="11" r="4.6" fill="#1f2937"/>
    <circle cx="12.5" cy="-1.6" r="1.2" fill="#fff"/><circle cx="12.5" cy="1.6" r="1.2" fill="#fff"/>
    <path d="M14,-3 q4,-4 6,-3 M14,3 q4,4 6,3" stroke="#1f2937" stroke-width="1.2" fill="none"/>
  </g>
  <g id="burst">
    <circle r="12" fill="#fde047" opacity=".9"/>
    <path d="M0,-20 V-13 M0,20 V13 M-20,0 H-13 M20,0 H13 M-14,-14 l5,5 M14,14 l-5,-5 M-14,14 l5,-5 M14,-14 l-5,5"
          stroke="#f97316" stroke-width="3" stroke-linecap="round"/>
    <text y="4" text-anchor="middle" font-size="9" font-weight="700" fill="#7c2d12">POP</text>
  </g>
  <g id="knightUpper">{KNIGHT_UPPER}</g>
</defs>
"""

knight = f"""
<g class="knight"><g transform="translate({CX},{GROUND}) scale(1.25)"><g class="hop">
  <rect x="-11" y="-17" width="8" height="15" rx="2" fill="#475569"/>
  <rect x="3" y="-17" width="8" height="15" rx="2" fill="#475569"/>
  <rect x="-13" y="-4" width="11" height="5" rx="2.5" fill="#334155"/>
  <rect x="2" y="-4" width="11" height="5" rx="2.5" fill="#334155"/>
  <use href="#knightUpper"/>
  <circle cx="-5" cy="-53" r="2" fill="#38bdf8"/><circle cx="5" cy="-53" r="2" fill="#38bdf8"/>
  <g class="swing">{SWORD}</g>
</g></g></g>
"""

bot = f"""
<g class="bot"><g transform="translate({BOT[0]},{BOT[1]})"><g class="hover">
  <path class="jet" d="M-12,34 q4,16 6,0 z M6,34 q4,16 6,0 z" fill="#38bdf8"/>
  <line x1="0" y1="-38" x2="0" y2="-50" stroke="#94a3b8" stroke-width="3"/>
  <circle class="ant" cy="-53" r="5"/>
  <rect x="-33" y="4" width="11" height="24" rx="5.5" fill="#94a3b8"/>
  <rect x="22" y="4" width="11" height="24" rx="5.5" fill="#94a3b8"/>
  <rect x="-20" y="0" width="40" height="34" rx="9" fill="#cbd5e1" stroke="#64748b" stroke-width="1.5"/>
  <circle class="charge" cy="17" r="6.5" fill="#a78bfa" filter="url(#soft)"/>
  <rect x="-27" y="-38" width="54" height="38" rx="11" fill="#e2e8f0" stroke="#64748b" stroke-width="1.5"/>
  <rect x="-21" y="-32" width="42" height="25" rx="6" fill="#0f172a"/>
  <rect x="-14" y="-26" width="9" height="9" rx="2.5" fill="#22d3ee" filter="url(#soft)"/>
  <rect x="5" y="-26" width="9" height="9" rx="2.5" fill="#22d3ee" filter="url(#soft)"/>
  <path d="M-6,-13 q6,4 12,0" stroke="#22d3ee" stroke-width="2" fill="none" stroke-linecap="round"/>
  <text y="27" text-anchor="middle" font-size="7" font-weight="700" fill="#4c1d95">AI</text>
</g></g></g>
"""

rest = f"""
<g class="rest">
  <ellipse cx="{CX - 4}" cy="{GROUND + 1}" rx="30" ry="9" fill="#475569"/>
  <ellipse cx="{CX - 4}" cy="{GROUND - 3}" rx="26" ry="7" fill="#64748b"/>
  <g transform="translate({CX + 34},{GROUND + 2}) rotate(8)">{SWORD.replace('y="-64"', 'y="-62"')}</g>
  <g transform="translate({CX - 6},{GROUND - 6}) scale(1.2)"><g class="breathe">
    <rect x="-6" y="-17" width="18" height="7" rx="3" fill="#334155"/>
    <rect x="6" y="-13" width="7" height="16" rx="3" fill="#334155"/>
    <rect x="4" y="1" width="11" height="5" rx="2.5" fill="#1e293b"/>
    <rect x="-4" y="-19" width="20" height="7" rx="3" fill="#475569"/>
    <rect x="11" y="-15" width="7" height="18" rx="3" fill="#475569"/>
    <rect x="10" y="1" width="12" height="5" rx="2.5" fill="#334155"/>
    <use href="#knightUpper" transform="translate(0,-2)"/>
    <path d="M-7,-54 q2,-2 4,0 M3,-54 q2,-2 4,0" stroke="#38bdf8" stroke-width="1.6" fill="none" stroke-linecap="round"/>
  </g></g>
  <g transform="translate({CX + 62},{GROUND})">
    <rect x="-7" y="-14" width="14" height="14" rx="3" fill="#f8fafc" stroke="#94a3b8"/>
    <path d="M7,-11 q6,0 6,4 q0,4 -6,4" stroke="#94a3b8" stroke-width="2" fill="none"/>
    <rect x="-5" y="-11" width="10" height="3" fill="#78350f"/>
    <path class="steam" d="M-3,-17 q-3,-4 0,-8 M3,-17 q3,-4 0,-8" stroke="#e2e8f0" stroke-width="1.5" fill="none"/>
  </g>
  <g class="zzz" font-family="monospace" font-weight="700" fill="#c4b5fd">
    <text class="z" x="{CX + 20}" y="{GROUND - 80}" font-size="12">z</text>
    <text class="z" x="{CX + 28}" y="{GROUND - 90}" font-size="16" style="animation-delay:-1s">z</text>
    <text class="z" x="{CX + 36}" y="{GROUND - 100}" font-size="20" style="animation-delay:-2s">Z</text>
  </g>
</g>
"""

joke = f"""
<g class="j1" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" text-anchor="middle">
  <rect x="{CX - 175}" y="88" width="350" height="78" rx="14" fill="#f8fafc" stroke="#a78bfa" stroke-width="2"/>
  <path d="M{CX - 20},165 l14,22 l6,-22 z" fill="#f8fafc" stroke="#a78bfa" stroke-width="2" stroke-linejoin="round"/>
  <rect x="{CX - 22}" y="160" width="30" height="5" fill="#f8fafc"/>
  <text x="{CX}" y="120" font-size="15" fill="#1e293b">Why do devs love dark mode?</text>
  <text class="j2" x="{CX}" y="148" font-size="15" font-weight="700" fill="#7c3aed">Because light attracts bugs!</text>
</g>
"""

screen_content = f"""
<g clip-path="url(#screen)">
  <rect x="{SCREEN[0]}" y="{SCREEN[1]}" width="{SCREEN[2]}" height="{SCREEN[3]}" fill="url(#lightScreen)"/>
  <rect x="{SCREEN[0]}" y="{SCREEN[1]}" width="{SCREEN[2]}" height="{SCREEN[3]}" fill="url(#grid)"/>
  <g class="dark">
    <rect x="{SCREEN[0]}" y="{SCREEN[1]}" width="{SCREEN[2]}" height="{SCREEN[3]}" fill="url(#darkScreen)"/>
    <circle cx="350" cy="110" r="1" fill="#fff"/><circle cx="420" cy="90" r="1.3" fill="#fff"/>
    <circle cx="610" cy="120" r="1" fill="#fff"/><circle cx="660" cy="95" r="1.4" fill="#fff"/>
    <circle cx="560" cy="80" r=".9" fill="#fff"/>
  </g>
  <rect x="{SCREEN[0]}" y="{GROUND + 2}" width="{SCREEN[2]}" height="30" fill="#334155" opacity=".55"/>
  <line x1="{SCREEN[0]}" y1="{GROUND + 2}" x2="{SCREEN[0] + SCREEN[2]}" y2="{GROUND + 2}" stroke="#64748b" stroke-width="2"/>
  <g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11.5">{''.join(status_svg)}</g>
  <g transform="translate(645,54)">
    <rect class="pill" width="40" height="18" rx="9"/>
    <circle class="knob" cx="9" cy="9" r="7" fill="#fff"/>
  </g>
  {knight}
  {bot}
  {''.join(lasers)}
  {''.join(bugs)}
  {''.join(bursts)}
  <circle class="flash" r="40" fill="#fff" filter="url(#soft)"/>
  <circle class="boom" r="60" fill="url(#fire)"/>
  <circle class="ring" r="40" fill="none" stroke="#fde047" stroke-width="4"/>
  <text class="dmtext" x="{CX}" y="125" text-anchor="middle" font-family="ui-monospace,Menlo,Consolas,monospace"
        font-size="24" font-weight="800" fill="#c4b5fd" filter="url(#soft)">DARK MODE: ON</text>
  <text class="ok" x="{CX}" y="125" text-anchor="middle" font-family="ui-monospace,Menlo,Consolas,monospace"
        font-size="18" font-weight="700" fill="#86efac">ALL BUGS FIXED</text>
  {rest}
  {joke}
</g>
"""

monitor = f"""
<rect class="mglow" x="280" y="22" width="440" height="320" rx="26" fill="#6366f1" filter="url(#blur)"/>
<path d="M470,330 h60 l12,42 h-84 z" fill="#1e293b"/>
<rect x="430" y="368" width="140" height="10" rx="5" fill="#334155"/>
<rect x="290" y="30" width="420" height="300" rx="18" fill="#1e293b" stroke="#475569" stroke-width="2"/>
<circle cx="500" cy="322" r="3" fill="#22d3ee" class="glow"/>
{screen_content}
"""

sky = f"""
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{''.join(stars)}
<g class="shoot"><line x1="780" y1="40" x2="840" y2="10" stroke="url(#trail)" stroke-width="2" stroke-linecap="round" transform="rotate(0)"/></g>
<g class="shoot2"><line x1="300" y1="30" x2="350" y2="5" stroke="url(#trail)" stroke-width="1.6" stroke-linecap="round"/></g>
<circle class="glow" cx="860" cy="110" r="120" fill="url(#moonGlow)"/>
<circle cx="860" cy="110" r="46" fill="url(#moonFill)"/>
<circle cx="845" cy="96" r="8" fill="#cbd5e1" opacity=".55"/>
<circle cx="874" cy="124" r="11" fill="#cbd5e1" opacity=".45"/>
<circle cx="878" cy="92" r="5" fill="#cbd5e1" opacity=".5"/>
<circle cx="846" cy="128" r="4" fill="#cbd5e1" opacity=".5"/>
<path d="M0,{H} V408 Q160,372 330,394 T700,388 T1000,396 V{H} Z" fill="#0b1229"/>
<path d="M0,{H} V430 Q220,404 480,424 T1000,418 V{H} Z" fill="#060a1a"/>
<g font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
  <text x="44" y="190" font-size="27" font-weight="800" fill="#f8fafc" filter="url(#soft)">knightDev-night</text>
  <text x="46" y="220" font-size="13" fill="#a5b4fc">// coding under the moonlight</text>
</g>
"""

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
 aria-label="A knight on a computer screen fights bugs, turns into an AI bot, switches on dark mode, blows up the bugs, rests and tells a joke">
<style>{''.join(css)}</style>
{defs}
{sky}
{monitor}
</svg>
"""

out = Path(__file__).resolve().parent.parent / "assets" / "night-scene.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg, encoding="utf-8")
print(f"wrote {out} ({len(svg) // 1024} KB)")
