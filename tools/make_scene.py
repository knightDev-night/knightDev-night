"""Generate assets/night-scene.svg, the animated header for the profile README.

Story (one 32s loop, all CSS animation so it plays inside a GitHub README):
  1. Ninja phase   - a ninja-samurai runs, jumps and turns to track bugs, cutting them down with a katana.
  2. Notice        - more bugs appear; he sheds his armour and boots up as an AI bot.
  3. AI phase      - the bot flies around casting magic that hits several bugs at once
                     (chain lightning, shockwave, homing orbs).
  4. Swarm         - a huge swarm arrives; the bot raises a spell circle and switches the
                     computer to dark mode. New bugs flee from the dark.
  5. Finale        - the bot dashes through the frozen bugs with afterimages, strikes a victory pose.
  6. Rest + joke   - "Why do devs love dark mode? Because light attracts bugs!"

The monitor stands on a perspective floor under the night sky. Bugs come from the outside world:
crawlers walk across the floor and leap into the screen, flyers swoop in from the sky.

Run:  python tools/make_scene.py
"""
import math
import random
from pathlib import Path

random.seed(11)
W, H = 1000, 470
T = 32  # seconds per loop
SX0, SY0, SX1, SY1 = 256, 40, 744, 330  # screen area
CX, G = 500, 300  # screen center x, ground line
HORIZON = 200     # horizon of the outside world (high: the camera looks down on the monitor)
CAM_S, CAM_X, CAM_Y = 1.18, -90, -4   # the monitor is drawn closer to the camera: scaled about the canvas
BY = G - 41       # bot origin when standing on the floor (feet at G)


def loc(X, Y):
    """Canvas point -> monitor-local point (inverse of the camera transform)."""
    return (X - CAM_X) / CAM_S, (Y - CAM_Y) / CAM_S
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

css: list[str] = []
uid = 0


def name(prefix="a"):
    global uid
    uid += 1
    return f"{prefix}{uid}"


def K(cls, pts, fmt, timing="linear", dur=T, extra=""):
    """Keyframes from points (t%, *values). fmt(*values) -> css declarations."""
    pts = sorted(pts, key=lambda p: p[0])
    if pts[0][0] > 0:
        pts = [(0,) + tuple(pts[0][1:])] + pts
    if pts[-1][0] < 100:
        pts = pts + [(100,) + tuple(pts[-1][1:])]
    body = "".join(f"{p[0]:.2f}%{{{fmt(*p[1:])}}}" for p in pts)
    css.append(f"@keyframes {cls}{{{body}}}")
    css.append(f".{cls}{{animation:{cls} {dur}s {timing} infinite;{extra}}}")
    return cls


def V(cls, windows, f=0.3):
    """Visibility windows [(on%, off%), ...]."""
    pts = []
    for a, b in windows:
        pts += [(0, 1)] if a <= 0 else [(a - f, 0), (a, 1)]
        pts += [(100, 1)] if b >= 100 else [(b, 1), (b + f, 0)]
    return K(cls, pts, lambda o: f"opacity:{o}")


def tr(x, y, r=0, sx=1, s=1):
    return f"transform:translate({x:.1f}px,{y:.1f}px) rotate({r:.1f}deg) scale({sx * s:.2f},{s:.2f})"


def loop(rule):
    css.append(rule)


# ======================================================================= shapes
NINJA_BACK = """
  <g transform="translate(-6,-62)"><g class="scarf">
    <path d="M0,0 C-14,-2 -24,4 -38,0 C-30,6 -22,8 -12,8 C-20,12 -30,16 -40,14 C-26,20 -10,14 2,6 Z" fill="#dc2626"/>
    <path d="M0,2 C-12,4 -22,10 -34,9 C-22,14 -10,10 2,6 Z" fill="#991b1b"/>
  </g></g>
  <path d="M-16,-34 L4,-82" stroke="#111827" stroke-width="5" stroke-linecap="round"/>
  <path d="M1,-74 L6,-86" stroke="#7f1d1d" stroke-width="4" stroke-linecap="round"/>
  <ellipse cx="2" cy="-74" rx="5" ry="1.8" fill="#d4a017" transform="rotate(-68 2 -74)"/>
"""
NINJA_HELMET = """
  <path d="M-14,-68 Q-24,-60 -22,-50 L-12,-54 Q-18,-58 -10,-66 Z" fill="#4b5563" stroke="#d4a017" stroke-width=".8"/>
  <path d="M-12,-64 Q-20,-56 -17,-47 L-8,-52 Z" fill="#374151" stroke="#d4a017" stroke-width=".8"/>
  <ellipse cx="3" cy="-71" rx="17" ry="15.5" fill="url(#helm)"/>
  <path d="M-13,-74 Q3,-92 19,-74" fill="none" stroke="#d4a017" stroke-width="1.6"/>
  <path d="M-7,-84 Q4,-77 15,-84 Q12,-98 22,-102 Q14,-88 4,-86 Q-6,-88 -14,-102 Q-4,-98 -7,-84 Z" fill="url(#gold)"/>
  <circle cx="4" cy="-84" r="2.4" fill="#fde68a"/>
"""
NINJA_FACE = """
  <path d="M-6,-75 H20 Q22,-68 20,-63 H-6 Z" fill="#020617"/>
  <path d="M3,-71.5 l7,1.6 l-7,1.8 z" fill="#67e8f9" filter="url(#glow)"/>
  <path d="M12.5,-71 l6,1.4 l-6,1.6 z" fill="#67e8f9" filter="url(#glow)"/>
  <path d="M-4,-63 H20 Q19,-55 10,-53 H-2 Z" fill="#1f2937" stroke="#4b5563" stroke-width=".6"/>
  <path d="M8,-60 h8 M8,-57.5 h7" stroke="#6b7280" stroke-width=".8"/>
"""
NINJA_CHEST = """
  <rect x="-12" y="-54" width="24" height="27" rx="7" fill="#111827"/>
  <path d="M-11,-52 H11 V-41 Q0,-35 -11,-41 Z" fill="url(#armor)" stroke="#d4a017" stroke-width=".9"/>
  <path d="M-10,-47 H10 M-10,-43.5 H10" stroke="#111827" stroke-width=".8"/>
  <path d="M-3,-50 a3,3 0 1 0 5,2 a2.4,2.4 0 1 1 -5,-2 z" fill="#d4a017"/>
  <rect x="-12.5" y="-35" width="25" height="5" rx="2" fill="#b91c1c"/>
  <path d="M-9,-31 q-4,6 -8,9 M-7,-31 q-1,6 -4,10" stroke="#b91c1c" stroke-width="2.4" stroke-linecap="round" fill="none"/>
  <path d="M-12,-30 h7.6 v8 h-7.6 z M-4,-30 h8 v8.5 h-8 z M4.4,-30 h7.6 v8 h-7.6 z" fill="url(#armor)" stroke="#d4a017" stroke-width=".7"/>
"""
NINJA_SODE = """
  <path d="M-4,-6 H10 L12,8 H-2 Z" fill="url(#armor)" stroke="#d4a017" stroke-width=".9"/>
  <path d="M-3,-1 H11 M-2.5,3.5 H11.5" stroke="#111827" stroke-width=".8"/>
"""
KATANA = """
  <rect x="-9" y="-1.9" width="15" height="3.8" rx="1.6" fill="#7f1d1d"/>
  <path d="M-8,-1.9 l2,3.8 l2,-3.8 l2,3.8 l2,-3.8 l2,3.8 l2,-3.8" stroke="#fca5a5" stroke-width=".6" fill="none"/>
  <ellipse cx="6.5" rx="1.8" ry="5" fill="#d4a017"/>
  <path d="M8,-1.8 Q32,-3.6 56,-8.5 L57,-7.2 Q32,-0.4 8,1.8 Z" fill="url(#blade)" stroke="#94a3b8" stroke-width=".5"/>
  <path d="M10,-1 Q32,-2.6 54,-7" stroke="#fff" stroke-width=".6" fill="none" opacity=".9"/>
"""

BOT_CAPE = """
  <path d="M-12,-8 C-30,6 -44,26 -62,40 Q-46,46 -30,42 Q-14,46 6,34 L12,-6 Z" fill="url(#cape)" stroke="#67e8f9" stroke-width=".9"/>
  <path d="M-14,4 l-10,10 h-8 M-8,14 l-12,12 M-2,22 l-6,10 h-10 M-30,22 h-10 l-6,6" stroke="#a5f3fc" stroke-width=".8" fill="none" opacity=".75"/>
  <circle cx="-32" cy="14" r="1.4" fill="#a5f3fc"/><circle cx="-20" cy="26" r="1.4" fill="#a5f3fc"/>
  <circle cx="-18" cy="32" r="1.4" fill="#a5f3fc"/><circle cx="-46" cy="28" r="1.4" fill="#a5f3fc"/>
"""
BOT_BODY = """
  <g transform="translate(-6.5,22)"><g class="blegB"><rect x="-4.5" y="0" width="9" height="16" rx="4.5" fill="url(#white)" stroke="#94a3b8" stroke-width=".7"/>
    <rect x="-5.5" y="12" width="12" height="6" rx="3" fill="#334155"/></g></g>
  <g transform="translate(6.5,22)"><g class="blegF"><rect x="-4.5" y="0" width="9" height="16" rx="4.5" fill="url(#white)" stroke="#94a3b8" stroke-width=".7"/>
    <rect x="-5.5" y="12" width="12" height="6" rx="3" fill="#334155"/></g></g>
  <g transform="translate(-14,-1)"><rect x="-3.5" y="0" width="7" height="17" rx="3.5" fill="url(#white)" stroke="#94a3b8" stroke-width=".7"/>
    <circle cy="1" r="3.4" fill="#334155"/><circle cx="-1" cy="18" r="4.4" fill="#f8fafc" stroke="#94a3b8" stroke-width=".7"/></g>
  <rect x="-15" y="-6" width="30" height="30" rx="11" fill="url(#white)" stroke="#94a3b8" stroke-width=".8"/>
  <rect x="-15" y="14" width="30" height="4" fill="#334155"/>
  <rect x="-8" y="-1" width="16" height="11" rx="2.2" fill="#0f172a" stroke="#22d3ee" stroke-width=".9"/>
  <g class="bface"><text x="0" y="7" text-anchor="middle" font-size="6.5" font-weight="800" fill="#67e8f9" font-family="Arial,sans-serif">AI</text></g>
  <path d="M-10,1 h2 M-10,4.5 h2 M-10,8 h2 M8,1 h2 M8,4.5 h2 M8,8 h2" stroke="#22d3ee" stroke-width=".7"/>
  <rect x="-4" y="-9" width="8" height="5" rx="2" fill="#334155"/>
"""
BOT_HEAD = """
  <circle cx="-23" cy="-32" r="8.5" fill="url(#white)" stroke="#94a3b8" stroke-width=".8"/>
  <circle cx="-23" cy="-32" r="5" fill="none" stroke="#22d3ee" stroke-width="2.6" filter="url(#glow)"/>
  <circle cx="0" cy="-32" r="26" fill="url(#white)" stroke="#94a3b8" stroke-width=".9"/>
  <path d="M-12,-54 Q2,-60 16,-52" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".9"/>
  <ellipse cx="4" cy="-30" rx="19.5" ry="15" fill="url(#visor)"/>
  <path d="M-8,-41 Q2,-45 14,-41" stroke="#fff" stroke-width="1.6" fill="none" opacity=".25" stroke-linecap="round"/>
"""
BOT_ARM = """
  <rect x="-3.5" y="0" width="7" height="18" rx="3.5" fill="url(#white)" stroke="#94a3b8" stroke-width=".7"/>
  <circle cy="1" r="3.6" fill="#334155"/>
  <circle cy="19" r="4.6" fill="#f8fafc" stroke="#94a3b8" stroke-width=".7"/>
"""

BUG_CRAWL = """
  <g class="legs" stroke="#1e1b2e" stroke-width="1.7" stroke-linecap="round" fill="none">
    <path d="M-6,-6 l-3,-4 l-3,-1 M0,-7 l0,-5 l-2,-2 M6,-6 l3,-4 l3,0 M-6,6 l-3,4 l-3,1 M0,7 l0,5 l-2,2 M6,6 l3,4 l3,0"/>
  </g>
  <ellipse rx="11.5" ry="8.5" fill="url(#shell)" stroke="#fb7185" stroke-width="1.1"/>
  <path d="M-11,0 H7" stroke="#fb7185" stroke-width="1"/>
  <rect x="-7" y="-5" width="3" height="2" fill="#e879f9"/><rect x="-3" y="3" width="2.4" height="2" fill="#22d3ee"/>
  <rect x="2" y="-4.5" width="2" height="2" fill="#fb7185"/>
  <circle cx="11.5" r="5.8" fill="#140f24" stroke="#fb7185" stroke-width=".9"/>
  <circle cx="13.5" cy="-2.2" r="3" fill="#ff2d55" opacity=".35"/><circle cx="13.5" cy="2.2" r="3" fill="#ff2d55" opacity=".35"/>
  <circle cx="13.5" cy="-2.2" r="1.5" fill="#ff4d6d"/><circle cx="13.5" cy="2.2" r="1.5" fill="#ff4d6d"/>
  <path d="M15,-4 q5,-6 9,-4 M15,4 q5,6 9,4" stroke="#fb7185" stroke-width="1" fill="none"/>
"""
BUG_FLY = """
  <g transform="translate(-2,-6)"><g class="wing">
    <ellipse cx="-6" cy="-7" rx="8" ry="10" fill="#f0abfc" fill-opacity=".35" stroke="#e879f9" stroke-width=".9" transform="rotate(-25 -6 -7)"/>
    <ellipse cx="4" cy="-8" rx="7" ry="10" fill="#a5f3fc" fill-opacity=".3" stroke="#67e8f9" stroke-width=".9" transform="rotate(20 4 -8)"/>
  </g></g>
  <path d="M-4,7 l-2,5 M1,7 l0,5 M5,6 l2,5" stroke="#1e1b2e" stroke-width="1.4" stroke-linecap="round"/>
  <ellipse rx="10" ry="7.5" fill="url(#shell)" stroke="#e879f9" stroke-width="1.1"/>
  <path d="M-6,-6 v12 M-1,-7.4 v14.8" stroke="#e879f9" stroke-width=".8" opacity=".7"/>
  <circle cx="9" cy="-1" r="6" fill="#140f24" stroke="#e879f9" stroke-width=".9"/>
  <circle cx="10.5" cy="-1.5" r="4" fill="#ff2d55" opacity=".35"/>
  <circle cx="10.5" cy="-1.5" r="2.4" fill="#ff4d6d"/><circle cx="11.3" cy="-2.3" r=".8" fill="#fff"/>
"""

# ======================================================================= small loops
loop("@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}.tw{animation:tw 3s ease-in-out infinite}")
loop("@keyframes pulse{0%,100%{opacity:.5}50%{opacity:.95}}.pulse{animation:pulse 5s ease-in-out infinite}")
loop("@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}.float{animation:float 6s ease-in-out infinite}")
loop("@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 6s linear infinite}.spinf{animation:spin 1.6s linear infinite}")
loop("@keyframes spinr{to{transform:rotate(-360deg)}}.spinr{animation:spinr 4s linear infinite}")
loop("@keyframes scarf{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(9deg)}}.scarf{animation:scarf .7s ease-in-out infinite}")
loop("@keyframes cape{0%,100%{transform:skewY(-4deg) rotate(-3deg)}50%{transform:skewY(5deg) rotate(4deg)}}.cape{animation:cape 1.4s ease-in-out infinite}")
loop(".bbody{transform-origin:0 40px}")
loop("@keyframes legs{0%{transform:rotate(-10deg)}100%{transform:rotate(10deg)}}.legs{animation:legs .16s linear infinite alternate}")
loop("@keyframes wing{0%{transform:scaleY(1)}100%{transform:scaleY(.25)}}.wing{animation:wing .07s linear infinite alternate}")
loop("@keyframes gl{0%,88%,100%{transform:translate(0,0)}90%{transform:translate(2px,-1px)}93%{transform:translate(-2px,1px)}96%{transform:translate(1px,0)}}"
     ".gl{animation:gl 1.8s steps(1) infinite}")
loop("@keyframes z{0%{transform:translate(0,0);opacity:0}20%{opacity:1}100%{transform:translate(16px,-36px);opacity:0}}.z{animation:z 3s ease-out infinite}")
loop("@keyframes steam{0%{transform:translateY(0);opacity:0}30%{opacity:.8}100%{transform:translateY(-14px);opacity:0}}.steam{animation:steam 2.2s ease-out infinite}")
loop("@keyframes shoot{0%{transform:translate(0,0);opacity:0}2%{opacity:1}6%,100%{transform:translate(-260px,130px);opacity:0}}"
     ".shoot{animation:shoot 11s ease-out infinite}.shoot2{animation:shoot 17s ease-out -6s infinite}")
loop("@keyframes star4{0%,100%{transform:scale(.2);opacity:0}50%{transform:scale(1);opacity:1}}.star4{animation:star4 .9s ease-in-out infinite}")

# ======================================================================= bugs
bug_svg, fx_svg = [], []


def unwrap(angles):
    out = [angles[0]]
    for a in angles[1:]:
        while a - out[-1] > 180:
            a -= 360
        while a - out[-1] < -180:
            a += 360
        out.append(a)
    return out


def shatter(x, y, t):
    c = name("x")
    K(c, [(0, x, y, 0, 0), (t - 0.05, x, y, 0, 0), (t, x, y, .3, 1), (t + 1.6, x, y, 1.7, 0)],
      lambda X, Y, s, o: f"{tr(X, Y, 45 * s, 1, s)};opacity:{o}", timing="ease-out")
    fx_svg.append(f'<g class="{c}"><use href="#shatter"/></g>')


def slash(x, y, t, f=1, color="#ffffff"):
    c = name("s")
    K(c, [(0, x, y, .5, 0), (t - 0.15, x, y, .5, 0), (t, x, y, 1, 1), (t + 0.9, x, y, 1.25, 0)],
      lambda X, Y, s, o: f"{tr(X, Y, 0, f, s)};opacity:{o}", timing="ease-out")
    fx_svg.append(f'<g class="{c}"><use href="#slash" style="color:{color}"/></g>')


def bug(kind, pts, kill=None):
    """kind 'c' crawler or 'f' flyer. pts: [(t, x, y), ...]. Dies with a pixel shatter at `kill`."""
    pts = [p if len(p) == 4 else (*p, 1) for p in pts]
    rots, sxs = [], []
    last_sx = 1
    for i, (t, x, y, _) in enumerate(pts):
        j = i + 1 if i + 1 < len(pts) else i - 1
        dx, dy = pts[j][1] - x, pts[j][2] - y
        if j < i:
            dx, dy = -dx, -dy
        if kind == "c":
            rots.append(math.degrees(math.atan2(dy, dx)) if (dx or dy) else (rots[-1] if rots else 0))
            sxs.append(1)
        else:
            if abs(dx) > 0.5:
                last_sx = 1 if dx > 0 else -1
            rots.append(0)
            sxs.append(last_sx)
    rots = unwrap(rots)
    frames = [(t, x, y, r, sx, sc) for (t, x, y, sc), r, sx in zip(pts, rots, sxs)]
    if kill is not None:
        t, x, y, r, sx, _ = frames[-1]
        if t < kill:
            frames.append((kill, x, y, r, sx, 1))
        frames.append((kill + 0.35, x, y, r, sx, 0))
        shatter(x, y, kill)
    c = K(name("b"), frames, lambda X, Y, r, sx, s: tr(X, Y, r, sx, s))
    d = -random.uniform(0, 1.8)
    bug_svg.append(f'<g class="{c}"><g class="gl" style="animation-delay:{d:.2f}s"><use href="#bug{kind}"/></g></g>')


def enter_fx(x, y, t):
    """A small digital ripple where a bug passes through the glass into the screen."""
    c = name("e")
    K(c, [(0, x, y, .2, 0), (t - 0.1, x, y, .2, 0), (t, x, y, .4, 1), (t + 1.4, x, y, 1.6, 0)],
      lambda X, Y, sc, o: f"{tr(X, Y, 0, 1, sc)};opacity:{o}", timing="ease-out")
    fx_svg.append(f'<g class="{c}"><use href="#enter"/></g>')


def outside_route(kind, x, y):
    """Waypoints (fraction, x, y, scale) from the outside world to the point where the bug enters the screen."""
    left = x < CX
    if kind == "c":  # walk across the floor towards the monitor, then leap through the side of the screen
        sx, sy = loc(-80 if left else W + 80, random.uniform(330, 440))
        fx, fy = loc(170 if left else W - 170, 390)
        ex, ey = (SX0 + 6 if left else SX1 - 6), CRAWL_Y
        route = [(0, sx, sy, 1.2), (0.66, fx, fy, 1.05)]
        for u in (0.25, 0.5, 0.75):  # jump arc
            route.append((0.66 + 0.34 * u, fx + (ex - fx) * u, fy + (ey - fy) * u - 110 * math.sin(math.pi * u), 1.05 - 0.05 * u))
        return route + [(1.0, ex, ey, 1)]
    if y < 170 and random.random() < 0.7:  # from the sky above
        start = loc(CAM_X + CAM_S * (x + (x - CX) * 0.9) + random.uniform(-60, 60), -80)
    else:  # from the sides
        start = loc(-80 if left else W + 80, random.uniform(20, 200))
    ex, ey = x, y
    for i in range(1, 301):  # first point of the straight path that is inside the screen
        u = i / 300
        px, py = start[0] + (x - start[0]) * u, start[1] + (y - start[1]) * u
        if SX0 + 4 < px < SX1 - 4 and SY0 + 4 < py < SY1 - 4:
            ex, ey = px, py
            break
    return [(0, *start, 1.15), (1.0, ex, ey, 1)]


def timed(route, t0, d):
    """Place a route on the timeline from t0 to t0+d (clamped so it never starts before the loop does)."""
    pts = [(t0 + f * d, X, Y, sc) for f, X, Y, sc in route]
    lo = 0.05
    if pts[0][0] < lo:
        j = next(i for i, p in enumerate(pts) if p[0] >= lo)
        a, b = pts[j - 1], pts[j]
        u = (lo - a[0]) / (b[0] - a[0])
        pts = [(lo, *(a[k] + (b[k] - a[k]) * u for k in (1, 2, 3)))] + pts[j:]
    return pts


def approach(kind, x, y, spawn, arrive, kill, d=6):
    """Bug comes in from outside, enters the screen at `spawn`, reaches (x, y) at `arrive`, dies at `kill`."""
    route = outside_route(kind, x, y)
    pts = timed(route, spawn - d, d)
    enter_fx(route[-1][1], route[-1][2], spawn)
    bug(kind, pts + [(arrive, x, y, 1)], kill)


CRAWL_Y = G - 9

# ======================================================================= gait (natural walking / running)
DT = 0.1  # sampling step in % of the loop (= 32 ms)


def smooth(u):
    return u * u * (3 - 2 * u)


def sample_path(keys):
    """Sample (t, x, y) keyframes with an ease-in-out between keys, every DT %."""
    keys = sorted(keys)
    out, j = [], 0
    for i in range(int(round(100 / DT)) + 1):
        t = i * DT
        while j < len(keys) - 2 and t > keys[j + 1][0]:
            j += 1
        (t0, x0, y0), (t1, x1, y1) = keys[j], keys[min(j + 1, len(keys) - 1)]
        u = 0 if t1 == t0 else max(0, min(1, (t - t0) / (t1 - t0)))
        e = smooth(u)
        out.append((t, x0 + (x1 - x0) * e, y0 + (y1 - y0) * e))
    return out


def compress(pts, eps=0.25):
    """Drop samples that a straight line between their neighbours already describes."""
    keep = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = keep[-1], pts[i], pts[i + 1]
        u = (b[0] - a[0]) / (c[0] - a[0])
        if any(abs(a[k] + (c[k] - a[k]) * u - b[k]) > eps for k in range(1, len(b))):
            keep.append(b)
    keep.append(pts[-1])
    return keep


def gait(prefix, keys, ground, stride, leg_amp, bob_amp, lean_max, shadow_lift):
    """Keyframes for position, legs, body bob/lean and shadow, all driven by the actual speed."""
    path = sample_path(keys)
    legB, legF, body, shadow = [], [], [], []
    phase, lean = 0.0, 0.0
    for i, (t, x, y) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        dx = abs(b[1] - a[1])
        v = dx / ((b[0] - a[0]) * T / 100)  # px per second
        phase += dx / 2 / stride * math.pi
        k = min(1.0, v / 110)
        air = y < ground - 3
        target = 0 if air else lean_max * min(1.0, v / 260)
        lean += (target - lean) * 0.25
        if air:
            lb, lf, bob = 34, -30, 0
        else:
            lb, lf = -leg_amp * k * math.sin(phase), leg_amp * k * math.sin(phase)
            bob = -abs(math.sin(phase)) * bob_amp * k
        legB.append((t, lb))
        legF.append((t, lf))
        body.append((t, bob, lean))
        shadow.append((t, x, max(.3, min(1, 1 - (ground - y) / shadow_lift))))
    K(f"{prefix}pos", compress(path), lambda x, y: f"transform:translate({x:.1f}px,{y:.1f}px)")
    K(f"{prefix}legB", compress(legB, .8), lambda r: f"transform:rotate({r:.0f}deg)")
    K(f"{prefix}legF", compress(legF, .8), lambda r: f"transform:rotate({r:.0f}deg)")
    K(f"{prefix}body", compress(body, .2), lambda bb, r: f"transform:translateY({bb:.1f}px) rotate({r:.1f}deg)")
    K(f"{prefix}sh", compress(shadow, .01), lambda x, sc: f"transform:translate({x:.1f}px,{G + 1}px) scale({sc:.2f})")
    keys = sorted(keys)
    for (t0, x0, y0), (t1, x1, y1) in zip(keys, keys[1:]):  # dust: kick-off and skid of every run
        if abs(x1 - x0) > 40 and y0 >= ground - 3:
            dust(x0, t0 + 0.2, -1 if x1 > x0 else 1)
            if y1 >= ground - 3:
                dust(x1, t1 - 0.1, 1 if x1 > x0 else -1)


def dust(x, t, d):
    c = name("d")
    K(c, [(0, x, 0, .3), (t - 0.05, x, 0, .3), (t, x, .9, .5), (t + 1.6, x + d * 18, 0, 1.4)],
      lambda X, o, sc: f"transform:translate({X:.0f}px,{G - 3}px) scale({sc});opacity:{o}", timing="ease-out")
    fx_svg.append(f'<g class="{c}"><use href="#dust"/></g>')



# ======================================================================= 1. ninja phase
ninja_pos = [(0, 500, G), (2.5, 500, G), (3.6, 515, G), (5.8, 515, G), (7.6, 420, G), (10.6, 420, G),
             (11.2, 402, G - 56), (11.6, 398, G - 58), (12.4, 395, G), (13.9, 395, G), (15.4, 560, G),
             (17.8, 560, G), (18.6, 588, G - 56), (19.1, 594, G - 56), (19.8, 600, G), (21, 600, G),
             (22.4, 470, G), (24.4, 470, G), (25.4, 500, G), (100, 500, G)]
ninja_face = [(0, 1), (5.2, 1), (5.8, -1), (13.2, -1), (13.8, 1), (20.4, 1), (21, -1), (24.6, -1),
              (25.2, 1), (26.1, 1), (26.35, -1), (26.6, 1), (28.4, 1), (28.9, -1), (29.5, -1), (30, 1)]
kills = [4, 8, 11.5, 15.6, 19, 22.6, 26.5]
arm = [(0, 15)]
for k in kills:
    arm += [(k - 1.0, 15), (k - 0.45, -115), (k, 80), (k + 0.5, 80), (k + 1.0, 15)]
gait("n", ninja_pos, G, stride=15, leg_amp=34, bob_amp=3, lean_max=12, shadow_lift=110)
K("nface", ninja_face, lambda f: f"transform:scaleX({f})", timing="ease-in-out")
K("narm", arm, lambda a: f"transform:rotate({a}deg)", timing="ease-in-out")

approach("c", 553, CRAWL_Y, 1.5, 4, 4);         slash(553, CRAWL_Y - 8, 4, 1)
approach("c", 382, CRAWL_Y, 4.5, 8, 8);         slash(382, CRAWL_Y - 8, 8, -1)
approach("f", 362, G - 78, 9, 11.5, 11.5); slash(362, G - 80, 11.5, -1)
approach("c", 598, CRAWL_Y, 11.6, 15.6, 15.6);  slash(598, CRAWL_Y - 8, 15.6, 1)
approach("f", 632, G - 78, 16.5, 19, 19); slash(632, G - 80, 19, 1)
approach("c", 432, CRAWL_Y, 18.6, 22.6, 22.6);  slash(432, CRAWL_Y - 8, 22.6, -1)
approach("c", 462, CRAWL_Y, 22.5, 26.5, 26.5);  slash(462, CRAWL_Y - 8, 26.5, -1)
approach("c", 538, CRAWL_Y, 22.5, 26.5, 26.5);  slash(538, CRAWL_Y - 8, 26.5, 1)

# ======================================================================= 3. AI phase
bot_pos = [(t, x, BY) for t, x in [(0, 500), (35, 500), (36.6, 420), (39.8, 420), (42.4, 600), (45.4, 600),
                                     (47, 500), (50.2, 500), (52.4, 380), (55, 380), (56.8, 620), (59, 620),
                                     (60.4, 500), (67.6, 500)]]
bot_face = [(0, 1), (45.4, 1), (46, -1), (50.2, -1), (50.8, 1), (55, 1), (55.6, -1), (59, -1), (59.6, 1)]
bot_arm = [(0, 0)]
casts = {39: ("chain", 1, (420, BY)), 44: ("shock", 1, (600, BY)), 49: ("orbs", -1, (500, BY)),
         54: ("chain", 1, (380, BY)), 58: ("orbs", -1, (620, BY))}
groups = {
    39: [(585, 165, "f"), (640, CRAWL_Y, "c"), (702, 215, "f")],
    44: [(530, 185, "f"), (675, 195, "f"), (650, CRAWL_Y, "c")],
    49: [(330, CRAWL_Y, "c"), (405, 225, "f"), (300, 150, "f")],
    54: [(560, 165, "f"), (625, CRAWL_Y, "c"), (700, 115, "f")],
    58: [(455, CRAWL_Y, "c"), (330, 200, "f"), (420, 100, "f")],
}
spawns = {39: 28.6, 44: 35, 49: 40, 54: 45, 58: 49}
portal_windows = []


def jag(points, amp=7):
    d = f"M{points[0][0]:.0f},{points[0][1]:.0f}"
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        L = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny = -(y2 - y1) / L, (x2 - x1) / L
        for s in range(1, 6):
            u = s / 6
            o = random.uniform(-amp, amp)
            d += f" L{x1 + (x2 - x1) * u + nx * o:.0f},{y1 + (y2 - y1) * u + ny * o:.0f}"
        d += f" L{x2:.0f},{y2:.0f}"
    return d


for k, (kind, f, (bx, by)) in casts.items():
    hand = (bx + f * 33, by - 1)
    targets = groups[k]
    for i, (x, y, bk) in enumerate(targets):
        approach(bk, x, y, spawns[k] + i * 0.5, k - 1.5 - i * 0.2, k)
    if kind == "shock":
        bot_arm += [(k - 1.4, 0), (k - 0.9, -170), (k - 0.3, -170), (k, -60), (k + 0.6, 0)]
        c = name("w")
        K(c, [(0, .2, 0), (k - 0.2, .2, 0), (k - 0.1, .3, 1), (k + 1.2, 2.3, 0)],
          lambda s, o: f"transform:translate({bx}px,{by}px) scale({s});opacity:{o}", timing="ease-out")
        fx_svg.append(f'<g class="{c}"><circle r="48" fill="none" stroke="#67e8f9" stroke-width="5" filter="url(#glow)"/>'
                      f'<circle r="48" fill="url(#shock)"/></g>')
        continue
    bot_arm += [(k - 1.6, 0), (k - 1.2, -90), (k + 0.4, -90), (k + 0.8, 0)]
    portal_windows.append((k - 1.3, k + 0.4))
    if kind == "chain":
        order = sorted(targets, key=lambda p: math.hypot(p[0] - hand[0], p[1] - hand[1]))
        pts = [hand] + [(x, y) for x, y, _ in order]
        d = jag(pts)
        c = name("z")
        K(c, [(0, 0), (k - 0.7, 0), (k - 0.6, 1), (k - 0.4, .4), (k - 0.25, 1), (k - 0.1, .5), (k, 1), (k + 0.35, 0)],
          lambda o: f"opacity:{o}")
        fx_svg.append(f'<g class="{c}"><path d="{d}" stroke="#22d3ee" stroke-width="6" fill="none" opacity=".55" filter="url(#glow)"/>'
                      f'<path d="{d}" stroke="#ecfeff" stroke-width="1.8" fill="none"/></g>')
    else:
        for x, y, _ in targets:
            c = name("o")
            K(c, [(0, hand[0], hand[1], 0), (k - 1.0, hand[0], hand[1], 0), (k - 0.95, hand[0], hand[1], 1),
                  (k, x, y, 1), (k + 0.15, x, y, 0)],
              lambda X, Y, o: f"transform:translate({X:.0f}px,{Y:.0f}px);opacity:{o}", timing="ease-in")
            fx_svg.append(f'<g class="{c}"><circle r="9" fill="#a78bfa" opacity=".45" filter="url(#glow)"/>'
                          f'<circle r="5" fill="#ede9fe"/><circle r="5" fill="none" stroke="#c084fc" stroke-width="2"/></g>')

# ======================================================================= 4. swarm + dark mode
inner = [(560, 110, "f"), (700, 160, "f"), (612, 240, "f"), (682, CRAWL_Y, "c"), (588, CRAWL_Y, "c"),
         (440, 245, "f"), (418, CRAWL_Y, "c"), (330, CRAWL_Y, "c"), (318, 195, "f"), (392, 140, "f")]
dash_kills = [69 + i * 1.0 for i in range(len(inner))]
for i, ((x, y, kind), k) in enumerate(zip(inner, dash_kills)):
    approach(kind, x, y, 60.2 + i * 0.22, 64.4 + i * 0.12, k)

outer = [(300, 120, "f"), (290, 205, "f"), (300, CRAWL_Y, "c"), (700, 130, "f"), (710, 220, "f"),
         (700, CRAWL_Y, "c"), (340, 60, "f"), (450, 56, "f"), (590, 60, "f"), (690, 64, "f")]
for i, (x, y, kind) in enumerate(outer):
    route = outside_route(kind, x, y)
    t_in = 62 + i * 0.2
    fwd = timed(route, t_in - 4.5, 4.5)
    back = [(69.2 + (1 - f) * 4.5, X, Y, sc) for f, X, Y, sc in reversed(route)]
    enter_fx(route[-1][1], route[-1][2], t_in)
    bug(kind, fwd + [(66.2, x, y, 1), (68.6, x, y, 1)] + back)

# special move: raise arm, spell circle above head, beam to the dark-mode switch
bot_arm += [(63.4, 0), (64, -170), (66.4, -170), (67, 0)]
TOGGLE = (710, 59)

# finale: dash through the frozen bugs
prev = (500, BY)
prev_f = 1
for (x, y, kind), k in zip(inner, dash_kills):
    f = 1 if x > prev[0] else -1
    high = y < CRAWL_Y - 20
    tx = x - f * (70 if high else 30)
    bot_pos += [(k - 0.6, *prev), (k - 0.15, tx, BY)]
    bot_face += [(k - 0.65, prev_f), (k - 0.5, f)]
    bot_arm += [(k - 0.5, 0), (k - 0.15, -125 if high else -105), (k + 0.25, -105), (k + 0.5, 0)]
    if high:  # crescent wave from the blade up to the bug
        c = name("v")
        hx, hy = tx + f * 26, BY - 10
        ang = math.degrees(math.atan2(y - hy, (x - hx) * f))
        K(c, [(0, hx, hy, 0), (k - 0.3, hx, hy, 0), (k - 0.25, hx, hy, 1), (k, x, y, 1), (k + 0.1, x, y, 0)],
          lambda X, Y, o, f=f, ang=ang: f"transform:translate({X:.0f}px,{Y:.0f}px) scale({f},1) rotate({ang:.0f}deg);opacity:{o}")
        fx_svg.append(f'<g class="{c}"><use href="#wave"/></g>')
    slash(x, y - 4, k, f, "#22d3ee")
    prev, prev_f = (tx, BY), f
bot_pos += [(79.2, *prev), (80.4, 500, BY), (80.9, 500, BY - 30), (81.4, 500, BY), (84, 470, BY), (100, 470, BY)]
bot_face += [(79.2, prev_f), (79.8, 1)]
bot_arm += [(79.6, 0), (80.6, -165), (82.4, -165), (83, 0), (90, 0), (90.5, -150), (91, -120),
            (91.5, -150), (92, -120), (92.5, 0)]
gait("b", bot_pos, BY, stride=13, leg_amp=32, bob_amp=2.5, lean_max=14, shadow_lift=120)
K("bface", bot_face, lambda f: f"transform:scaleX({f})", timing="ease-in-out")
K("barm", bot_arm, lambda a: f"transform:rotate({a}deg)", timing="ease-in-out")

# ======================================================================= visibility + effects
V("ninja", [(0, 32.2)], f=0.15)
V("bot", [(32.4, 97.9)], f=0.2)
V("orbit", [(35, 60), (68, 80)])
V("portal", portal_windows, f=0.2)
V("ghost", [(68.4, 79.4)])
V("bigcircle", [(63.8, 66.8)])
V("beam", [(65.1, 66.2)], f=0.1)
V("eyesHappy", [(0, 83.6), (88.8, 100)])
V("eyesSleep", [(83.6, 88.8)])
V("restprops", [(83.6, 97.9)])
V("zzz", [(84.6, 88.6)])
V("victory", [(80.4, 83)])
V("fixed", [(80.2, 86)])
V("dmtext", [(66, 69)])
V("j1", [(89, 97.6)])
V("j2", [(92.5, 97.6)])
V("n1", [(28.2, 30.6)])
V("n2", [(60.6, 63)])
V("aura", [(30.8, 32.6)])
V("dstars", [(67.5, 97.9)], f=1)
K("auraS", [(0, .3), (30.8, .3), (32.4, 1.6)], lambda s: f"transform:scale({s})")
K("bigS", [(0, 0), (63.8, 0), (65, 1.3), (66.4, 1.3), (66.8, 0)], lambda s: f"transform:scale({s},{s * .35:.2f})")
K("flash", [(0, 0, 0), (32, .2, 1), (33.4, 3.2, 0)], lambda s, o: f"transform:scale({s});opacity:{o}", timing="ease-out")
K("capeU", [(0, 0), (32.4, 0), (34, 1)], lambda s: f"transform:scaleX({s})", timing="ease-out")
K("ripple", [(0, 0), (66.1, 0), (68.4, 48), (100, 48)], lambda s: f"transform:scale({s})", timing="ease-in")
K("knob", [(0, 0), (66, 0), (66.4, 20)], lambda x: f"transform:translateX({x}px)")
K("pill", [(0, "#fbbf24"), (66, "#fbbf24"), (66.4, "#7c3aed")], lambda c: f"fill:{c}")
K("reboot", [(0, 1), (1.4, 0), (97.8, 0), (98.8, 1)], lambda o: f"opacity:{o}")

# armour flying off during the transformation (piece center cx,cy relative to the ninja's feet)
armor_svg = []
for sym, (cx, cy), (dx, dy, rot) in [("nHelmet", (3, -75), (-80, -120, -260)),
                                     ("nChest", (0, -42), (-30, 40, 120)),
                                     ("nSode", (8, -46), (95, 10, 200)),
                                     ("katana", (18, -42), (70, -150, 620)),
                                     ("nScarf", (-20, -60), (-150, -80, -90))]:
    c = name("p")
    K(c, [(0, 0, 0, 0, 0), (32.1, 0, 0, 0, 0), (32.2, 0, 0, 0, 1), (35, dx, dy, rot, 0)],
      lambda X, Y, r, o: f"transform:translate({500 + cx + X}px,{G + cy + Y}px) rotate({r}deg);opacity:{o}", timing="ease-out")
    armor_svg.append(f'<g class="{c}"><use href="#{sym}" transform="translate({-cx},{-cy})"/></g>')

status = [
    (0, 28, "&gt; ninja.exe  // hunting bugs...", "#0f172a"),
    (28.3, 35, "&gt; bugs++  armor.remove(); ai.boot()", "#0f172a"),
    (35.3, 60.2, "&gt; AI mode: fixing bugs in parallel", "#0f172a"),
    (60.5, 63.6, "&gt; WARNING: massive bug swarm!", "#dc2626"),
    (63.9, 66.2, "&gt; casting theme.set('dark')...", "#4c1d95"),
    (66.5, 80, "&gt; dark mode ON  // no new bugs spawn", "#c4b5fd"),
    (80.3, 88.8, "&gt; 0 bugs left. taking a rest...", "#86efac"),
    (89.1, 97.8, "&gt; joke.tell()", "#c4b5fd"),
]
status_svg = []
for i, (a, b, text, color) in enumerate(status):
    V(f"st{i}", [(a, b)], f=0.25)
    status_svg.append(f'<text class="st{i}" x="270" y="60" fill="{color}">{text}</text>')

# ======================================================================= assemble

def ground():
    """Outside world: hills on the horizon and a floor whose grid runs to a vanishing point behind the monitor."""
    lines = []
    for i in range(-14, 15):
        lines.append(f'<line x1="{CX}" y1="{HORIZON}" x2="{CX + i * 115}" y2="{H}"/>')
    for k in range(1, 9):
        y = HORIZON + (H - HORIZON) * (k / 8) ** 2
        lines.append(f'<line x1="0" y1="{y:.0f}" x2="{W}" y2="{y:.0f}"/>')
    return (f'<path d="M0,{HORIZON + 2} L0,276 Q90,250 190,272 T360,266 T560,262 T760,270 T1000,258 L1000,{HORIZON + 2} Z" fill="#141640"/>'
            f'<path d="M0,{HORIZON + 2} L0,288 Q140,272 300,288 T640,284 T1000,282 L1000,{HORIZON + 2} Z" fill="#10133a"/>'
            f'<rect x="0" y="{HORIZON}" width="{W}" height="{H - HORIZON}" fill="url(#ground)"/>'
            f'<g stroke="url(#gridFade)" stroke-width="1">{"".join(lines)}</g>'
            f'<line x1="0" y1="{HORIZON}" x2="{W}" y2="{HORIZON}" stroke="#a5b4fc" stroke-opacity=".35"/>')



def inner_floor():
    vy, back, front = 150, 266, SY1
    k = (front - vy) / (back - vy)
    lines = []
    for bx in range(SX0 - 120, SX1 + 121, 40):
        lines.append(f'<line x1="{bx}" y1="{back}" x2="{CX + (bx - CX) * k:.0f}" y2="{front}"/>')
    for u in (0, .1, .24, .42, .66, 1):
        y = back + (front - back) * u * u if u else back
        lines.append(f'<line x1="{SX0}" y1="{y:.0f}" x2="{SX1}" y2="{y:.0f}"/>')
    return (f'<rect x="{SX0}" y="{back}" width="{SX1 - SX0}" height="{front - back}" fill="#334155" opacity=".35"/>'
            f'<g stroke="#64748b" stroke-opacity=".55" stroke-width="1">{"".join(lines)}</g>'
            f'<line x1="{SX0}" y1="{back}" x2="{SX1}" y2="{back}" stroke="#64748b" stroke-width="2"/>')


stars = "".join(
    f'<circle cx="{random.uniform(0, W):.0f}" cy="{random.uniform(0, HORIZON - 12):.0f}" r="{random.choice([.6, .8, 1, 1.3, 1.7])}" '
    f'fill="#fff" class="tw" style="animation-duration:{random.uniform(2, 5):.1f}s;animation-delay:{-random.uniform(0, 5):.1f}s"/>'
    for _ in range(110))

defs = f"""<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#020617"/><stop offset=".55" stop-color="#0a1540"/><stop offset="1" stop-color="#1e1b4b"/></linearGradient>
  <radialGradient id="moonFill" cx=".4" cy=".35" r=".7"><stop offset="0" stop-color="#fff"/><stop offset=".7" stop-color="#f1f5f9"/><stop offset="1" stop-color="#cbd5e1"/></radialGradient>
  <radialGradient id="moonGlow"><stop offset="0" stop-color="#f8fafc" stop-opacity=".9"/><stop offset=".35" stop-color="#e0e7ff" stop-opacity=".35"/><stop offset="1" stop-color="#e0e7ff" stop-opacity="0"/></radialGradient>
  <linearGradient id="light" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f0f9ff"/><stop offset="1" stop-color="#bfdbfe"/></linearGradient>
  <radialGradient id="darkG" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#1e1b4b"/><stop offset="1" stop-color="#070b1a"/></radialGradient>
  <linearGradient id="bezel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#6366f1"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
  <linearGradient id="trail" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>
  <linearGradient id="helm" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4b5563"/><stop offset=".5" stop-color="#1f2937"/><stop offset="1" stop-color="#0b0f19"/></linearGradient>
  <linearGradient id="armor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6b7280"/><stop offset="1" stop-color="#1f2937"/></linearGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fde68a"/><stop offset=".5" stop-color="#d4a017"/><stop offset="1" stop-color="#92400e"/></linearGradient>
  <linearGradient id="blade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f8fafc"/><stop offset="1" stop-color="#94a3b8"/></linearGradient>
  <linearGradient id="white" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#cbd5e1"/></linearGradient>
  <radialGradient id="visor" cx=".4" cy=".3" r=".8"><stop offset="0" stop-color="#1e293b"/><stop offset="1" stop-color="#020617"/></radialGradient>
  <linearGradient id="cape" x1="0" y1="0" x2="-1" y2="1"><stop offset="0" stop-color="#22d3ee" stop-opacity=".85"/><stop offset="1" stop-color="#3b82f6" stop-opacity=".25"/></linearGradient>
  <radialGradient id="shell" cx=".35" cy=".3" r=".8"><stop offset="0" stop-color="#4c1d95"/><stop offset="1" stop-color="#0f0a1e"/></radialGradient>
  <radialGradient id="shock"><stop offset=".6" stop-color="#22d3ee" stop-opacity="0"/><stop offset="1" stop-color="#22d3ee" stop-opacity=".35"/></radialGradient>
  <radialGradient id="auraG"><stop offset="0" stop-color="#fff"/><stop offset=".4" stop-color="#67e8f9" stop-opacity=".8"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
  <linearGradient id="beamG" x1="0" x2="1"><stop offset="0" stop-color="#a78bfa"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
  <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1848"/><stop offset=".35" stop-color="#0d1233"/><stop offset="1" stop-color="#050816"/></linearGradient>
  <linearGradient id="gridFade" gradientUnits="userSpaceOnUse" x1="0" y1="{HORIZON}" x2="0" y2="{H}"><stop offset="0" stop-color="#818cf8" stop-opacity="0"/><stop offset="1" stop-color="#818cf8" stop-opacity=".45"/></linearGradient>
  <radialGradient id="pool"><stop offset="0" stop-color="#38bdf8" stop-opacity=".38"/><stop offset=".6" stop-color="#6366f1" stop-opacity=".12"/><stop offset="1" stop-color="#6366f1" stop-opacity="0"/></radialGradient>
  <radialGradient id="shadowG"><stop offset="0" stop-color="#000" stop-opacity=".75"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>
  <linearGradient id="caseTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#334155"/><stop offset="1" stop-color="#0f172a"/></linearGradient>
  <linearGradient id="baseG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#475569"/><stop offset="1" stop-color="#1e293b"/></linearGradient>
  <pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24,0 H0 V24" fill="none" stroke="#3b82f6" stroke-opacity=".12"/></pattern>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="glow" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="screen"><rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" rx="6"/></clipPath>

  <g id="bugc">{BUG_CRAWL}</g>
  <g id="bugf">{BUG_FLY}</g>
  <g id="shatter">
    <rect x="-14" y="-3" width="5" height="5" fill="#fb7185"/><rect x="10" y="-6" width="5" height="5" fill="#e879f9"/>
    <rect x="-3" y="-15" width="4" height="4" fill="#22d3ee"/><rect x="2" y="11" width="5" height="5" fill="#fff"/>
    <rect x="-11" y="8" width="4" height="4" fill="#a78bfa"/><rect x="8" y="6" width="3" height="3" fill="#fb7185"/>
    <rect x="-9" y="-12" width="3" height="3" fill="#fff"/><rect x="11" y="-14" width="3" height="3" fill="#22d3ee"/>
    <circle r="7" fill="none" stroke="#fff" stroke-width="1.5"/>
  </g>
  <g id="enter"><ellipse rx="14" ry="14" fill="none" stroke="#67e8f9" stroke-width="2" filter="url(#glow)"/>
    <ellipse rx="8" ry="8" fill="none" stroke="#e879f9" stroke-width="1.2" stroke-dasharray="3 3"/>
    <rect x="-17" y="-2" width="5" height="3" fill="#67e8f9"/><rect x="12" y="1" width="6" height="2" fill="#e879f9"/>
    <rect x="-4" y="-17" width="3" height="5" fill="#fff"/></g>
  <g id="dust" fill="#cbd5e1" opacity=".75"><circle cx="-6" cy="0" r="4"/><circle cx="2" cy="-3" r="5"/><circle cx="9" cy="1" r="3.2"/></g>
  <g id="wave"><path d="M-6,-16 Q14,0 -6,16 Q4,0 -6,-16 Z" fill="#a5f3fc" filter="url(#glow)"/><path d="M-12,-10 Q2,0 -12,10" stroke="#22d3ee" stroke-width="2" fill="none" opacity=".6"/></g>
  <g id="slash"><path d="M-16,-20 Q22,-6 -4,26 Q10,-2 -16,-20 Z" fill="currentColor" filter="url(#glow)" opacity=".95"/></g>
  <g id="nHelmet">{NINJA_HELMET}</g>
  <g id="nChest">{NINJA_CHEST}</g>
  <g id="nSode"><g transform="translate(6,-48)">{NINJA_SODE}</g></g>
  <g id="katana"><g transform="translate(18,-42) rotate(-28)">{KATANA}</g></g>
  <g id="nScarf"><g transform="translate(-6,-62)"><path d="M0,0 C-14,-2 -24,4 -38,0 C-30,6 -22,8 -12,8 C-20,12 -30,16 -40,14 C-26,20 -10,14 2,6 Z" fill="#dc2626"/></g></g>
  <g id="botGhost"><circle cy="-32" r="26" fill="#22d3ee"/><rect x="-15" y="-6" width="30" height="30" rx="11" fill="#22d3ee"/>
    <path d="M-12,-8 C-30,6 -44,26 -62,40 Q-30,46 6,34 Z" fill="#22d3ee"/></g>
  <g id="spell">
    <circle r="22" fill="none" stroke="#a78bfa" stroke-width="2"/><circle r="17" fill="none" stroke="#67e8f9" stroke-width="1.2" stroke-dasharray="3 3"/>
    <path d="M0,-17 L14.7,8.5 L-14.7,8.5 Z M0,17 L14.7,-8.5 L-14.7,-8.5 Z" fill="none" stroke="#c4b5fd" stroke-width="1.2"/>
    <circle r="4" fill="#ede9fe"/>
  </g>
</defs>"""

ninja = f"""
<g class="ninja"><g class="npos"><g class="nface"><g transform="scale(1.15)"><g class="nbody">
  {NINJA_BACK}
  <g transform="translate(-3,-30)"><g class="nlegB">
    <path d="M-5,0 L-7,22 L2,22 L4,0 Z" fill="#0b0f19"/><path d="M-7,15 h9 M-7,18 h9" stroke="#7f1d1d" stroke-width="1.2"/>
    <ellipse cx="-1" cy="26" rx="6" ry="3.4" fill="#020617"/></g></g>
  <g transform="translate(4,-30)"><g class="nlegF">
    <path d="M-5,0 L-6,22 L4,22 L5,0 Z" fill="#1f2937"/><path d="M-6,15 h10 M-6,18 h10" stroke="#b91c1c" stroke-width="1.2"/>
    <ellipse cx="1" cy="26" rx="6.5" ry="3.4" fill="#0b0f19"/></g></g>
  <use href="#nChest"/>
  <use href="#nHelmet"/>
  {NINJA_FACE}
  <g transform="translate(6,-48)"><g class="narm">
    {NINJA_SODE}
    <rect x="-3" y="0" width="7" height="14" rx="3.5" fill="#1f2937"/>
    <circle cx="0.5" cy="15" r="4.2" fill="#4b5563" stroke="#d4a017" stroke-width=".7"/>
    <g transform="translate(1,15) rotate(-62)">{KATANA}</g>
  </g></g>
</g></g></g></g></g>
<g transform="translate(500,{G - 45})"><g class="aura"><circle class="auraS" r="46" fill="url(#auraG)"/></g></g>
"""

bot_parts = f"""
  <g transform="translate(14,-4)"><g class="capeU"><g class="cape"><g transform="translate(-14,4)">{BOT_CAPE}</g></g></g></g>
  {BOT_BODY}
  {BOT_HEAD}
  <g class="eyesHappy"><path d="M-6,-29 q4.5,-7 9,0 M8,-29 q4.5,-7 9,0" stroke="#67e8f9" stroke-width="3" fill="none" stroke-linecap="round" filter="url(#glow)"/></g>
  <g class="eyesSleep"><path d="M-6,-30 h9 M8,-30 h9" stroke="#67e8f9" stroke-width="2.8" stroke-linecap="round"/></g>
  <g transform="translate(15,-1)"><g class="barm">{BOT_ARM}</g></g>
  <g class="portal" transform="translate(46,-2) scale(.38,1)"><g class="spinf"><use href="#spell"/></g></g>
"""

ghosts = "".join(
    f'<g class="ghost"><g opacity="{op}"><g class="bpos" style="animation-delay:{d}s"><g class="bface" style="animation-delay:{d}s">'
    f'<use href="#botGhost"/></g></g></g></g>' for d, op in [(0.14, .28), (0.28, .14)])

bot = f"""
{ghosts}
<g class="bot"><g class="bpos">
  <g class="orbit" transform="scale(1,.35)"><g class="spin" style="animation-duration:1.8s">
    <circle cx="52" r="5" fill="#67e8f9" filter="url(#glow)"/><circle cx="-26" cy="45" r="5" fill="#a78bfa" filter="url(#glow)"/>
    <circle cx="-26" cy="-45" r="5" fill="#f0abfc" filter="url(#glow)"/></g></g>
  <g transform="translate(0,-95)"><g class="bigcircle"><g class="bigS"><g class="spinf"><use href="#spell" transform="scale(2)"/></g></g></g></g>
  <g class="bface"><g class="bbody">{bot_parts}</g></g>
  <g class="victory">
    <path class="star4" d="M-40,-60 l3,-9 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 z" fill="#fde68a"/>
    <path class="star4" d="M40,-70 l2,-6 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 z" fill="#a5f3fc" style="animation-delay:-.3s"/>
    <path class="star4" d="M46,-20 l2,-6 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 z" fill="#f0abfc" style="animation-delay:-.6s"/>
    <path class="star4" d="M-48,-14 l2,-6 l2,6 l6,2 l-6,2 l-2,6 l-2,-6 l-6,-2 z" fill="#a5f3fc" style="animation-delay:-.45s"/>
  </g>
</g></g>
<g transform="translate(500,{G - 45})"><circle class="flash" r="40" fill="#ecfeff"/></g>
"""

notice = f"""
<g class="n1"><g transform="translate(500,{G - 118})"><g class="float" style="animation-duration:.6s">
  <circle r="11" fill="#fde047" stroke="#0f172a" stroke-width="1.5"/><text y="5" text-anchor="middle" font-size="15" font-weight="900" fill="#0f172a" font-family="Arial">!</text></g></g></g>
<g class="n2"><g transform="translate(500,82)"><g class="float" style="animation-duration:.6s">
  <rect x="-16" y="-12" width="32" height="24" rx="12" fill="#f43f5e" stroke="#fff" stroke-width="1.5"/>
  <text y="5" text-anchor="middle" font-size="15" font-weight="900" fill="#fff" font-family="Arial">!!</text></g></g></g>
"""

rest_props = f"""
<g class="restprops">
  <g transform="translate(530,{G})">
    <rect x="-7" y="-14" width="14" height="14" rx="3" fill="#f8fafc" stroke="#94a3b8"/>
    <path d="M7,-11 q6,0 6,4 q0,4 -6,4" stroke="#94a3b8" stroke-width="2" fill="none"/>
    <rect x="-5" y="-11" width="10" height="3" fill="#78350f"/>
    <path class="steam" d="M-3,-17 q-3,-4 0,-8 M3,-17 q3,-4 0,-8" stroke="#e2e8f0" stroke-width="1.5" fill="none"/>
  </g>
</g>
<g class="zzz" font-family="{FONT}" font-weight="700" fill="#c4b5fd">
  <text class="z" x="492" y="{G - 100}" font-size="12">z</text>
  <text class="z" x="500" y="{G - 110}" font-size="16" style="animation-delay:-1s">z</text>
  <text class="z" x="508" y="{G - 120}" font-size="20" style="animation-delay:-2s">Z</text>
</g>
"""

joke = f"""
<g class="j1" font-family="{FONT}" text-anchor="middle">
  <rect x="{CX - 180}" y="74" width="360" height="78" rx="14" fill="#f8fafc" stroke="#a78bfa" stroke-width="2"/>
  <path d="M468,151 l-4,24 l20,-24 z" fill="#f8fafc" stroke="#a78bfa" stroke-width="2" stroke-linejoin="round"/>
  <rect x="462" y="146" width="26" height="5" fill="#f8fafc"/>
  <text x="{CX}" y="106" font-size="15" fill="#1e293b">Why do devs love dark mode?</text>
  <text class="j2" x="{CX}" y="134" font-size="15" font-weight="700" fill="#7c3aed">Because light attracts bugs!</text>
</g>
"""

screen = f"""
<g clip-path="url(#screen)">
  <rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" fill="url(#light)"/>
  <rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" fill="url(#grid)"/>
  <g transform="translate({TOGGLE[0]},{TOGGLE[1]})"><circle class="ripple" r="12" fill="url(#darkG)"/></g>
  <g class="dstars" opacity=".9">{''.join(f'<circle class="tw" cx="{random.uniform(SX0, SX1):.0f}" cy="{random.uniform(SY0 + 30, G - 20):.0f}" r="{random.choice([.7, 1, 1.3])}" fill="#fff" style="animation-delay:{-random.uniform(0, 3):.1f}s"/>' for _ in range(16))}</g>
  {inner_floor()}
  <g class="ninja"><ellipse class="nsh" rx="22" ry="5" fill="url(#shadowG)"/></g>
  <g class="bot"><ellipse class="bsh" rx="24" ry="5.5" fill="url(#shadowG)"/></g>
  <g font-family="{FONT}" font-size="11.5">{''.join(status_svg)}</g>
  <g transform="translate(690,50)"><rect class="pill" width="40" height="18" rx="9"/><circle class="knob" cx="9" cy="9" r="7" fill="#fff"/></g>
  {ninja}
  {''.join(armor_svg)}
  {bot}
  <line class="beam" x1="500" y1="73" x2="{TOGGLE[0]}" y2="{TOGGLE[1]}" stroke="url(#beamG)" stroke-width="4" stroke-linecap="round" filter="url(#glow)"/>
  {''.join(fx_svg)}
  {notice}
  <text class="dmtext" x="{CX}" y="112" text-anchor="middle" font-family="{FONT}" font-size="24" font-weight="800" fill="#c4b5fd" filter="url(#glow)">DARK MODE: ON</text>
  <text class="fixed" x="{CX}" y="112" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="700" fill="#86efac">ALL BUGS FIXED</text>
  {rest_props}
  {joke}
  <g class="reboot"><rect x="{SX0}" y="{SY0}" width="{SX1 - SX0}" height="{SY1 - SY0}" fill="#020617"/>
    <text x="{CX}" y="190" text-anchor="middle" font-family="{FONT}" font-size="13" fill="#67e8f9">rebooting...</text></g>
</g>
<g>{''.join(bug_svg)}</g>
"""

holo = f"""
<g stroke="#38bdf8" fill="none" stroke-width="1.6" opacity=".38">
  <g class="float"><path d="M96,96 a14,14 0 0 1 26,-8 a11,11 0 0 1 20,8 a9,9 0 0 1 -2,18 h-40 a9,9 0 0 1 -4,-18 z"/></g>
</g>
"""

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img"
 aria-label="A ninja on a computer screen fights bugs, turns into an AI bot casting magic, switches on dark mode, rests and tells a joke">
<style>{''.join(css)}</style>
{defs}
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
<g class="shoot"><line x1="780" y1="40" x2="840" y2="10" stroke="url(#trail)" stroke-width="2" stroke-linecap="round"/></g>
<g class="shoot2"><line x1="330" y1="22" x2="380" y2="-3" stroke="url(#trail)" stroke-width="1.6" stroke-linecap="round"/></g>
<circle class="pulse" cx="880" cy="110" r="125" fill="url(#moonGlow)"/>
<circle cx="880" cy="110" r="46" fill="url(#moonFill)"/>
<circle cx="865" cy="96" r="8" fill="#cbd5e1" opacity=".55"/><circle cx="894" cy="124" r="11" fill="#cbd5e1" opacity=".45"/>
<circle cx="898" cy="92" r="5" fill="#cbd5e1" opacity=".5"/><circle cx="866" cy="128" r="4" fill="#cbd5e1" opacity=".5"/>
{holo}
{ground()}
<g transform="translate({CAM_X},{CAM_Y}) scale({CAM_S})">
<ellipse cx="{CX}" cy="372" rx="400" ry="70" fill="url(#pool)"/>
<ellipse cx="{CX}" cy="374" rx="170" ry="22" fill="url(#shadowG)"/>
<rect class="pulse" x="232" y="10" width="536" height="344" rx="26" fill="#3b82f6" opacity=".45" filter="url(#blur)"/>
<path d="M474,340 h52 l8,26 h-68 z" fill="#1e293b"/><path d="M500,340 h26 l8,26 h-34 z" fill="#0f172a" opacity=".6"/>
<path d="M412,368 a88,13 0 0 0 176,0 v-6 a88,13 0 0 1 -176,0 z" fill="#1e293b"/>
<ellipse cx="{CX}" cy="362" rx="88" ry="13" fill="url(#baseG)"/>
<ellipse cx="{CX}" cy="362" rx="20" ry="4" fill="#0f172a" opacity=".7"/>
<path d="M256,2 H744 Q758,2 764,26 H236 Q242,2 256,2 Z" fill="url(#caseTop)"/>
<path d="M300,6 H700" stroke="#64748b" stroke-opacity=".5" stroke-width="1.2"/>
<rect x="240" y="24" width="520" height="322" rx="18" fill="#0f172a" stroke="url(#bezel)" stroke-width="2.5"/>
<circle class="pulse" cx="500" cy="338" r="3" fill="#22d3ee"/>
{screen}
</g>
</svg>
"""

out = Path(__file__).resolve().parent.parent / "assets" / "night-scene.svg"
out.parent.mkdir(exist_ok=True)
out.write_text(svg, encoding="utf-8")
print(f"wrote {out} ({len(svg) // 1024} KB)")
