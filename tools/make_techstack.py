"""Build the tech-stack "bookmarks" in two forms from one icon list.

  assets/techstack.svg  - auto-playing version for the README (GitHub images can't react to the mouse,
                          so it tours the tabs by itself: each icon glows and its name slides out).
  docs/index.html       - the portfolio site (GitHub Pages) with real bookmark tabs and hover glow.

Icons are embedded inline (cached in assets/icons/) because README images can't load external files.
Sources: skillicons.dev (MIT) and simple-icons 15.0.0 (CC0).

Run:  python tools/make_techstack.py
"""
import html
import random
import re
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICON_DIR = ROOT / "assets" / "icons"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
SI = "https://cdn.jsdelivr.net/npm/simple-icons@15.0.0/icons/{}.svg"
SK = "https://skillicons.dev/icons?i={}"

# (tab name, accent, tagline, [(label, source)])  source: "sk:id" | "si:slug:#hex" | "tile:TEXT:#hex"
CATEGORIES = [
    ("AI & LLM", "#22d3ee", "RAG, agents, evaluation and guardrails", [
        ("Python", "sk:py"), ("PyTorch", "sk:pytorch"), ("Hugging Face", "si:huggingface:#FFD21E"),
        ("OpenAI", "si:openai:#ffffff"), ("Anthropic", "si:anthropic:#D97757"), ("Gemini", "si:googlegemini:#8E75B2"),
        ("Llama", "si:meta:#0467DF"), ("LangChain", "si:langchain:#3fb6a8"), ("LangGraph", "si:langgraph:#a78bfa"),
        ("LlamaIndex", "tile:LI:#a78bfa"), ("CrewAI", "si:crewai:#FF5A50"), ("FastAPI", "sk:fastapi")]),
    ("Backend", "#a78bfa", "microservices, APIs and service design", [
        ("Java", "sk:java"), ("Kotlin", "sk:kotlin"), ("Go", "sk:go"), ("TypeScript", "sk:ts"),
        ("Spring Boot", "sk:spring"), ("Node.js", "sk:nodejs"), ("NestJS", "sk:nestjs"), ("Express", "sk:express"),
        ("Flask", "sk:flask"), ("GraphQL", "sk:graphql"), ("gRPC", "tile:gRPC:#22d3ee")]),
    ("Data & Streaming", "#f472b6", "event-driven pipelines and data stores", [
        ("Kafka", "sk:kafka"), ("RabbitMQ", "sk:rabbitmq"), ("PostgreSQL", "sk:postgres"), ("MySQL", "sk:mysql"),
        ("MongoDB", "sk:mongodb"), ("Redis", "sk:redis"), ("Elasticsearch", "sk:elasticsearch"), ("Prisma", "sk:prisma")]),
    ("Cloud & DevOps", "#34d399", "platforms, automation and observability", [
        ("AWS", "sk:aws"), ("Azure", "sk:azure"), ("Google Cloud", "sk:gcp"), ("Docker", "sk:docker"),
        ("Kubernetes", "sk:kubernetes"), ("Terraform", "sk:terraform"), ("GitHub Actions", "sk:githubactions"),
        ("GitLab CI", "sk:gitlab"), ("Jenkins", "sk:jenkins"), ("Prometheus", "sk:prometheus"),
        ("Grafana", "sk:grafana"), ("Linux", "sk:linux"), ("Bash", "sk:bash")]),
    ("Frontend", "#fbbf24", "product UI and design systems", [
        ("React", "sk:react"), ("Next.js", "sk:nextjs"), ("Angular", "sk:angular"), ("Redux", "sk:redux"),
        ("Tailwind CSS", "sk:tailwind"), ("Material UI", "sk:materialui"), ("D3.js", "sk:d3"),
        ("HTML5", "sk:html"), ("CSS3", "sk:css")]),
    ("Testing", "#fb7185", "reliable tests and delivery", [
        ("Jest", "sk:jest"), ("Vitest", "sk:vitest"), ("Cypress", "sk:cypress"), ("Git", "sk:git")]),
]


# ---------------------------------------------------------------- icons
def fetch(url, cache):
    if not cache.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "profile-builder"})
        cache.write_bytes(urllib.request.urlopen(req, timeout=20).read())
    return cache.read_text(encoding="utf-8")


def icon_inner(source, prefix):
    """Return SVG content drawn in a 0..256 box, with ids prefixed so icons don't clash."""
    ICON_DIR.mkdir(parents=True, exist_ok=True)
    kind, *rest = source.split(":", 1)
    if kind == "sk":
        raw = fetch(SK.format(rest[0]), ICON_DIR / f"sk-{rest[0]}.svg")
        inner = re.sub(r"^.*?<svg[^>]*>", "", raw, count=1, flags=re.S)
        inner = inner.rsplit("</svg>", 1)[0]
    elif kind == "si":
        slug, color = rest[0].split(":")
        raw = fetch(SI.format(slug), ICON_DIR / f"si-{slug}.svg")
        path = re.search(r'<path d="([^"]+)"', raw).group(1)
        inner = (f'<rect width="256" height="256" rx="60" fill="#242938"/>'
                 f'<g transform="translate(56,56) scale(6)"><path d="{path}" fill="{color}"/></g>')
    else:
        text, color = rest[0].split(":")
        size = 104 if len(text) <= 2 else 78
        inner = (f'<rect width="256" height="256" rx="60" fill="#242938"/>'
                 f'<text x="128" y="{128 + size * 0.36:.0f}" text-anchor="middle" font-family="{SANS}" font-size="{size}" '
                 f'font-weight="800" fill="{color}">{text}</text>')
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{prefix}{m.group(1)}"', inner)
    inner = re.sub(r'url\(#([^)]+)\)', lambda m: f'url(#{prefix}{m.group(1)})', inner)
    inner = re.sub(r'href="#([^"]+)"', lambda m: f'href="#{prefix}{m.group(1)}"', inner)
    return inner


ICONS = {}
for ci, (_, _, _, items) in enumerate(CATEGORIES):
    for ii, (label, src) in enumerate(items):
        ICONS[label] = icon_inner(src, f"c{ci}i{ii}_")


# ---------------------------------------------------------------- README: auto-playing SVG
def build_svg():
    W, H, TOP = 1000, 460, 60  # TOP: room for the "click me" banner
    STEP = 0.75  # seconds each icon is highlighted
    INTRO = 0.9
    durs = [INTRO + len(items) * STEP for *_, items in CATEGORIES]
    T = sum(durs)
    css = []

    def K(cls, pts, fmt):
        pts = sorted(pts, key=lambda p: p[0])
        if pts[0][0] > 0:
            pts = [(0,) + tuple(pts[0][1:])] + pts
        if pts[-1][0] < 100:
            pts = pts + [(100,) + tuple(pts[-1][1:])]
        body = "".join(f"{p[0]:.3f}%{{{fmt(*p[1:])}}}" for p in pts)
        css.append(f"@keyframes {cls}{{{body}}}.{cls}{{animation:{cls} {T:.2f}s ease-in-out infinite}}")

    pct = lambda s: s / T * 100
    css.append("@keyframes tw{0%,100%{opacity:.2}50%{opacity:.9}}.tw{animation:tw 3s ease-in-out infinite}")
    random.seed(5)
    out = [f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="22" fill="url(#panel)" stroke="#334155"/>']
    # call-to-action banner (the whole image links to the interactive site)
    css.append("@keyframes cta{0%,100%{transform:scale(1)}50%{transform:scale(1.045)}}.cta{animation:cta 1.6s ease-in-out infinite;"
               "transform-origin:500px 34px}@keyframes shine{0%{transform:translateX(-260px)}60%,100%{transform:translateX(560px)}}"
               ".shine{animation:shine 2.8s ease-in-out infinite}@keyframes tap{0%,100%{transform:translateY(0)}50%{transform:translateY(-5px)}}"
               ".tap{animation:tap .8s ease-in-out infinite}")
    bw = 470
    out.append(f'<g class="cta"><rect x="{500 - bw / 2}" y="14" width="{bw}" height="40" rx="20" fill="url(#ctaFill)" filter="url(#glow)"/>'
               f'<clipPath id="ctaClip"><rect x="{500 - bw / 2}" y="14" width="{bw}" height="40" rx="20"/></clipPath>'
               f'<g clip-path="url(#ctaClip)"><rect class="shine" x="{500 - bw / 2}" y="14" width="70" height="40" fill="#fff" opacity=".28" transform="skewX(-20)"/></g>'
               f'<g class="tap"><text x="{500 - bw / 2 + 26}" y="42" font-size="20">👆</text></g>'
               f'<text x="{500 + 14}" y="40" text-anchor="middle" font-family="{SANS}" font-size="16" font-weight="800" fill="#fff">'
               f'Click me · hover every stack yourself ✨</text></g>')
    out += [f'<circle class="tw" cx="{random.uniform(20, W - 20):.0f}" cy="{random.uniform(20, H - 20):.0f}" r="{random.choice([.7, 1, 1.3])}" '
            f'fill="#fff" style="animation-delay:{-random.uniform(0, 3):.1f}s"/>' for _ in range(36)]

    TAB_X, TAB_Y, TAB_W, TAB_H, TAB_GAP = 22, TOP + 34, 196, 48, 10
    PX, PY, PW, PH = 252, TOP + 26, 724, 348
    t0 = 0.0
    tabs, panels = [], []
    for ci, ((name, color, tagline, items), dur) in enumerate(zip(CATEGORIES, durs)):
        a, b = pct(t0), pct(t0 + dur)
        f = 0.25
        on = [(a - f, 0), (a, 1), (b, 1), (b + f, 0)] if ci else [(0, 1), (b, 1), (b + f, 0), (100 - f, 0), (100, 1)]
        K(f"on{ci}", on, lambda o: f"opacity:{o}")
        slide = [(a - f, 0), (a, 22), (b, 22), (b + f, 0)] if ci else [(0, 22), (b, 22), (b + f, 0), (100 - f, 0), (100, 22)]
        K(f"sl{ci}", slide, lambda x: f"transform:translateX({x}px)")
        y = TAB_Y + ci * (TAB_H + TAB_GAP)
        shape = f"M0,0 H{TAB_W - 14} Q{TAB_W},0 {TAB_W},14 V{TAB_H - 14} Q{TAB_W},{TAB_H} {TAB_W - 14},{TAB_H} H0 L14,{TAB_H / 2} Z"
        tabs.append(
            f'<g transform="translate({TAB_X},{y})"><g class="sl{ci}">'
            f'<path d="{shape}" fill="#111a33" stroke="{color}" stroke-opacity=".35"/>'
            f'<g class="on{ci}"><path d="{shape}" fill="{color}" fill-opacity=".18" stroke="{color}" stroke-width="2" filter="url(#glow)"/></g>'
            f'<circle cx="34" cy="{TAB_H / 2}" r="5" fill="{color}"/>'
            f'<text x="50" y="{TAB_H / 2 + 5}" font-family="{SANS}" font-size="15" font-weight="700" fill="#e2e8f0">{html.escape(name)}</text>'
            f'</g></g>')

        # panel content
        g = [f'<g class="on{ci}">',
             f'<rect x="{PX}" y="{PY}" width="{PW}" height="{PH}" rx="18" fill="#0f172a" fill-opacity=".7" stroke="{color}" stroke-width="1.6"/>',
             f'<text x="{PX + 30}" y="{PY + 46}" font-family="{SANS}" font-size="24" font-weight="800" fill="{color}">{html.escape(name)}</text>',
             f'<text x="{PX + 30}" y="{PY + 70}" font-family="{FONT}" font-size="12" fill="#94a3b8">// {html.escape(tagline)}</text>']
        cols, cell, size = 7, 96, 64  # 7 columns -> at most 2 rows, nothing spills out
        gx0, gy0 = PX + 34, PY + 100
        labels = []
        for ii, (label, _) in enumerate(items):
            cx = gx0 + (ii % cols) * cell
            cy = gy0 + (ii // cols) * 104
            s, e = pct(t0 + INTRO + ii * STEP), pct(t0 + INTRO + (ii + 1) * STEP)
            K(f"h{ci}_{ii}", [(s - 0.2, 0, 1), (s, 1, 1.12), (e - 0.15, 1, 1.12), (e + 0.1, 0, 1)],
              lambda o, sc: f"opacity:{o};transform:scale({sc})")
            K(f"g{ci}_{ii}", [(s - 0.2, 1), (s, 1.12), (e - 0.15, 1.12), (e + 0.1, 1)], lambda sc: f"transform:scale({sc})")
            K(f"lb{ci}_{ii}", [(s - 0.1, 0, 0), (s + 0.4, 1, 1), (e - 0.2, 1, 1), (e + 0.05, 0, 0)],
              lambda sx, o: f"transform:scaleX({sx});opacity:{o}")
            half = size / 2
            g.append(f'<g transform="translate({cx + half},{cy + half})">'
                     f'<g class="h{ci}_{ii}" style="opacity:0"><rect x="{-half - 6}" y="{-half - 6}" width="{size + 12}" height="{size + 12}" rx="20" '
                     f'fill="none" stroke="{color}" stroke-width="3" filter="url(#glowBig)"/></g>'
                     f'<g class="g{ci}_{ii}"><svg x="{-half}" y="{-half}" width="{size}" height="{size}" viewBox="0 0 256 256">{ICONS[label]}</svg></g></g>')
            lw = len(label) * 8.2 + 26
            ly = cy + half - 15
            if cx + size + 4 + lw <= PX + PW - 10:  # expand to the right
                lx, shape, tx = cx + size + 4, f"M0,0 H{lw} L{lw - 10},15 L{lw},30 H0 Z", 12
            else:  # near the right edge: expand to the left instead, so it stays inside the panel
                lx, shape, tx = cx - 4, f"M0,0 H{-lw} L{-lw + 10},15 L{-lw},30 H0 Z", -lw + 16
            labels.append(f'<g transform="translate({lx},{ly})"><g class="lb{ci}_{ii}" style="opacity:0">'
                          f'<path d="{shape}" fill="{color}" filter="url(#glow)"/>'
                          f'<text x="{tx}" y="20" font-family="{SANS}" font-size="13.5" font-weight="700" fill="#0b1229">{html.escape(label)}</text></g></g>')
        g += labels
        g.append("</g>")
        panels.append("".join(g))
        t0 += dur

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" '
           f'width="{W}" height="{H}" role="img" aria-label="Tech stack by category: '
           + html.escape("; ".join(f"{n}: " + ", ".join(l for l, _ in it) for n, _, _, it in CATEGORIES)) + '">'
           f'<style>{"".join(css)}</style><defs>'
           '<linearGradient id="ctaFill" x1="0" x2="1"><stop offset="0" stop-color="#06b6d4"/><stop offset=".5" stop-color="#7c3aed"/><stop offset="1" stop-color="#db2777"/></linearGradient>'
           '<linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1229"/><stop offset="1" stop-color="#140f2e"/></linearGradient>'
           '<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           '<filter id="glowBig" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
           f'</defs>{"".join(out)}{"".join(panels)}{"".join(tabs)}</svg>')
    (ROOT / "assets" / "techstack.svg").write_text(svg, encoding="utf-8")
    return T


# ---------------------------------------------------------------- website (GitHub Pages)
def build_site():
    docs = ROOT / "docs"
    docs.mkdir(exist_ok=True)
    for f in ["night-scene.svg", "architecture.svg", "skills.svg"]:
        shutil.copyfile(ROOT / "assets" / f, docs / f)

    tabs, panels = [], []
    for ci, (name, color, tagline, items) in enumerate(CATEGORIES):
        sel = "true" if ci == 0 else "false"
        tabs.append(f'<button class="tab" role="tab" id="tab{ci}" aria-controls="panel{ci}" aria-selected="{sel}" '
                    f'tabindex="{0 if ci == 0 else -1}" style="--c:{color}"><span class="dot"></span>{html.escape(name)}'
                    f'<span class="count">{len(items)}</span></button>')
        chips = "".join(
            f'<li class="stack" tabindex="0"><svg viewBox="0 0 256 256" aria-hidden="true">{ICONS[label]}</svg>'
            f'<span class="name">{html.escape(label)}</span></li>' for label, _ in items)
        panels.append(f'<div class="panel" role="tabpanel" id="panel{ci}" aria-labelledby="tab{ci}" style="--c:{color}"{"" if ci == 0 else " hidden"}>'
                      f'<h3>{html.escape(name)}</h3><p class="tagline">// {html.escape(tagline)}</p><ul class="grid">{chips}</ul></div>')

    page = TEMPLATE.replace("{{TABS}}", "".join(tabs)).replace("{{PANELS}}", "".join(panels))
    (docs / "index.html").write_text(page, encoding="utf-8")


TEMPLATE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>knightDev-night</title>
<meta name="description" content="AI / LLM engineering, backend and distributed systems, cloud platforms and full stack.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{--bg:#050816;--panel:#0b1229;--line:#1e293b;--text:#e2e8f0;--muted:#94a3b8;--accent:#a78bfa;--cyan:#22d3ee;
  --mono:'JetBrains Mono',ui-monospace,Menlo,Consolas,monospace;--sans:Inter,-apple-system,Segoe UI,Helvetica,Arial,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:radial-gradient(1200px 600px at 80% -10%,#1e1b4b 0,transparent 60%),linear-gradient(#020617,#0a1540 60%,#1e1b4b);
  background-attachment:fixed;color:var(--text);font-family:var(--sans);line-height:1.6;min-height:100vh}
body::before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.6;
  background-image:radial-gradient(1px 1px at 10% 20%,#fff,transparent),radial-gradient(1px 1px at 30% 70%,#fff,transparent),
  radial-gradient(1.5px 1.5px at 55% 35%,#fff,transparent),radial-gradient(1px 1px at 75% 15%,#fff,transparent),
  radial-gradient(1px 1px at 85% 60%,#fff,transparent),radial-gradient(1.5px 1.5px at 20% 90%,#fff,transparent),
  radial-gradient(1px 1px at 65% 85%,#fff,transparent),radial-gradient(1px 1px at 45% 10%,#fff,transparent);
  animation:twinkle 6s ease-in-out infinite alternate}
@keyframes twinkle{to{opacity:.25}}
a{color:var(--cyan)}
.wrap{max-width:1100px;margin:0 auto;padding:0 20px}
nav{position:sticky;top:0;z-index:10;backdrop-filter:blur(10px);background:rgba(5,8,22,.6);border-bottom:1px solid var(--line)}
nav .wrap{display:flex;align-items:center;justify-content:space-between;height:60px}
.logo{font-family:var(--mono);font-weight:600;color:#fff;text-decoration:none}
.logo span{color:var(--accent)}
nav ul{display:flex;gap:22px;list-style:none;margin:0;padding:0}
nav ul a{color:var(--muted);text-decoration:none;font-size:14px}
nav ul a:hover{color:#fff}
header.hero{padding:64px 0 24px;text-align:center}
.hero h1{font-size:clamp(34px,6vw,64px);margin:0;letter-spacing:-.02em}
.hero h1 .glow{background:linear-gradient(90deg,var(--cyan),var(--accent),#f472b6);-webkit-background-clip:text;background-clip:text;color:transparent}
.roles{color:var(--muted);font-size:clamp(14px,2vw,18px);margin:10px 0 0}
.typing{font-family:var(--mono);color:var(--accent);min-height:1.6em;margin:18px 0 28px}
.typing::after{content:"▋";animation:blink 1s steps(1) infinite;margin-left:2px}
@keyframes blink{50%{opacity:0}}
.scene{width:100%;height:auto;display:block;border-radius:22px;box-shadow:0 30px 80px -20px rgba(99,102,241,.45)}
section{padding:56px 0}
section h2{font-size:clamp(24px,3.5vw,34px);margin:0 0 6px}
section .sub{color:var(--muted);margin:0 0 28px;font-family:var(--mono);font-size:14px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.card{background:linear-gradient(135deg,#0b1229,#140f2e);border:1px solid var(--line);border-radius:18px;padding:22px;transition:transform .25s,border-color .25s,box-shadow .25s}
.card:hover{transform:translateY(-4px);border-color:var(--c);box-shadow:0 0 0 1px var(--c),0 18px 40px -18px var(--c)}
.card h3{margin:0 0 6px;color:var(--c)}
.card p{margin:0;color:var(--muted);font-size:14.5px}
/* tech stack bookmarks */
.stackbox{display:grid;grid-template-columns:230px 1fr;gap:18px;align-items:start}
.tabs{display:flex;flex-direction:column;gap:10px}
.tab{--c:var(--accent);position:relative;display:flex;align-items:center;gap:12px;width:100%;text-align:left;cursor:pointer;
  font:600 15px var(--sans);color:var(--text);background:#111a33;border:1px solid color-mix(in srgb,var(--c) 35%,transparent);
  padding:13px 18px 13px 30px;clip-path:polygon(0 0,calc(100% - 14px) 0,100% 50%,calc(100% - 14px) 100%,0 100%,14px 50%);
  transition:transform .25s,background .25s,box-shadow .25s}
.tab .dot{width:10px;height:10px;border-radius:50%;background:var(--c);box-shadow:0 0 10px var(--c)}
.tab .count{margin-left:auto;font:12px var(--mono);color:var(--c);padding-right:12px}
.tab:hover{transform:translateX(8px)}
.tab[aria-selected=true]{transform:translateX(22px);background:color-mix(in srgb,var(--c) 22%,#111a33);border-color:var(--c);
  filter:drop-shadow(0 0 10px color-mix(in srgb,var(--c) 70%,transparent))}
.tab:focus-visible{outline:2px solid var(--c);outline-offset:3px}
.panel{--c:var(--accent);background:rgba(15,23,42,.75);border:1.5px solid var(--c);border-radius:18px;padding:26px 28px 30px;min-height:360px;
  box-shadow:0 0 40px -18px var(--c);animation:fadein .35s ease}
@keyframes fadein{from{opacity:0;transform:translateY(6px)}}
.panel h3{margin:0;color:var(--c);font-size:26px}
.tagline{margin:2px 0 24px;color:var(--muted);font:13px var(--mono)}
.grid{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:22px 18px}
.stack{position:relative;display:flex;align-items:center;outline:none;cursor:default}
.stack svg{width:64px;height:64px;border-radius:16px;flex:none;transition:transform .25s,filter .25s;position:relative;z-index:2}
.stack .name{position:absolute;left:58px;z-index:1;white-space:nowrap;font-weight:700;font-size:14px;color:#0b1229;background:var(--c);
  padding:6px 22px 6px 16px;clip-path:polygon(0 0,100% 0,calc(100% - 10px) 50%,100% 100%,0 100%);
  max-width:0;opacity:0;overflow:hidden;transition:max-width .35s ease,opacity .2s,left .35s ease;pointer-events:none}
.stack:hover,.stack:focus-visible{z-index:5}
.stack:hover svg,.stack:focus-visible svg{transform:scale(1.14);filter:drop-shadow(0 0 10px var(--c)) drop-shadow(0 0 22px var(--c))}
.stack:hover .name,.stack:focus-visible .name{max-width:220px;opacity:1;left:72px}
.arch,.skills{width:100%;height:auto;display:block}
pre.code{background:#0b1229;border:1px solid var(--line);border-radius:16px;padding:22px;overflow:auto;font:13.5px/1.7 var(--mono);color:#cbd5e1}
.k{color:#c084fc}.s{color:#86efac}.f{color:#22d3ee}.c{color:#64748b}
footer{padding:50px 0 70px;text-align:center;color:var(--muted)}
.btn{display:inline-flex;align-items:center;gap:8px;padding:12px 22px;border-radius:999px;background:linear-gradient(90deg,#4f46e5,#7c3aed);
  color:#fff;text-decoration:none;font-weight:600;box-shadow:0 10px 30px -10px #7c3aed}
.btn:hover{filter:brightness(1.15)}
@media (max-width:760px){
  nav ul{display:none}
  .stackbox{grid-template-columns:1fr}
  .tabs{flex-direction:row;overflow-x:auto;padding-bottom:6px;scroll-snap-type:x mandatory}
  .tab{flex:none;width:auto;scroll-snap-align:start}
  .tab[aria-selected=true],.tab:hover{transform:translateY(-2px)}
  .panel{min-height:0;padding:20px}
  .stack svg{width:54px;height:54px}
}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
</head>
<body>
<nav><div class="wrap"><a class="logo" href="#top">knight<span>Dev</span>-night</a>
  <ul><li><a href="#do">What I do</a></li><li><a href="#stack">Tech stack</a></li><li><a href="#build">How I build</a></li></ul></div></nav>
<main id="top">
<header class="hero"><div class="wrap">
  <h1>Hi, I'm <span class="glow">knightDev-night</span></h1>
  <p class="roles">AI / LLM Engineering · Backend &amp; Distributed Systems · Cloud Platforms · Full Stack</p>
  <p class="typing" id="typing" aria-live="polite"></p>
  <img class="scene" src="night-scene.svg" alt="A ninja on a computer screen hunts bugs, becomes an AI bot that fights with magic, switches on dark mode, rests and tells a joke" width="1000" height="470">
</div></header>

<section id="do"><div class="wrap">
  <h2>⚡ What I do</h2><p class="sub">// four areas, one system</p>
  <div class="cards">
    <article class="card" style="--c:#22d3ee"><h3>AI / LLM Engineering</h3><p>Generative AI for enterprise workflows: RAG grounded in business documents, agents with tools and structured outputs, evaluation and guardrails.</p></article>
    <article class="card" style="--c:#a78bfa"><h3>Backend &amp; Distributed</h3><p>High-scale REST and gRPC microservices, Kafka-driven processing with idempotency, retries and dead-letter handling, transaction integrity.</p></article>
    <article class="card" style="--c:#34d399"><h3>Cloud &amp; Platform</h3><p>Kubernetes platforms, Terraform modules, CI/CD with safe rollbacks, OpenTelemetry observability, SLOs and incident response.</p></article>
    <article class="card" style="--c:#f472b6"><h3>Frontend &amp; Full Stack</h3><p>React and Next.js product features, accessible design systems, data-heavy dashboards and Node.js / NestJS services.</p></article>
  </div>
</div></section>

<section id="stack"><div class="wrap">
  <h2>🧰 Tech stack</h2><p class="sub">// pick a bookmark, hover a stack</p>
  <div class="stackbox">
    <div class="tabs" role="tablist" aria-label="Tech stack categories">{{TABS}}</div>
    <div>{{PANELS}}</div>
  </div>
</div></section>

<section id="build"><div class="wrap">
  <h2>🏗️ How I build</h2><p class="sub">// grounded LLM answers on event-driven services, observable end to end</p>
  <img class="arch" src="architecture.svg" alt="Architecture: a RAG and LLM pipeline and an event-driven backend on a Kubernetes platform" width="1000" height="600">
</div></section>

</main>
<footer><div class="wrap">
  <p><a class="btn" href="https://github.com/knightDev-night">★ Find me on GitHub</a></p>
  <p><small>Built under the moonlight · <a href="https://github.com/knightDev-night/knightDev-night">source</a></small></p>
</div></footer>
<script>
// bookmark tabs (click, arrow keys, Home/End)
const tabs=[...document.querySelectorAll('.tab')];
function select(t){tabs.forEach(x=>{const on=x===t;x.setAttribute('aria-selected',on);x.tabIndex=on?0:-1;
  document.getElementById(x.getAttribute('aria-controls')).hidden=!on});}
tabs.forEach((t,i)=>{t.addEventListener('click',()=>select(t));
  t.addEventListener('keydown',e=>{const k={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key];
    let n=null;if(k)n=tabs[(i+k+tabs.length)%tabs.length];if(e.key==='Home')n=tabs[0];if(e.key==='End')n=tabs[tabs.length-1];
    if(n){e.preventDefault();select(n);n.focus();}});});
// typing intro
const lines=["Building RAG pipelines and LLM agents for production","Designing event-driven, fault-tolerant microservices",
  "Running cloud-native platforms on Kubernetes","Shipping end-to-end, backend to UI"];
const el=document.getElementById('typing');let li=0,ci=0,del=false;
(function tick(){const s=lines[li];el.textContent=s.slice(0,ci);
  if(!del&&ci<s.length){ci++;setTimeout(tick,45)}else if(!del){del=true;setTimeout(tick,1400)}
  else if(ci>0){ci--;setTimeout(tick,22)}else{del=false;li=(li+1)%lines.length;setTimeout(tick,300)}})();
</script>
</body>
</html>
"""

if __name__ == "__main__":
    loop = build_svg()
    build_site()
    print(f"wrote assets/techstack.svg ({loop:.1f}s loop) and docs/index.html")
