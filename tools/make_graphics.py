"""Generate the README graphics: assets/skills.svg (skill cards) and assets/architecture.svg.

Run:  python tools/make_graphics.py
Both are CSS-animated SVGs that match the night-scene header (navy panels, neon accents).
"""
from pathlib import Path

FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
ASSETS = Path(__file__).resolve().parent.parent / "assets"

COMMON_DEFS = """
  <linearGradient id="panel" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1229"/><stop offset="1" stop-color="#140f2e"/></linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
"""

# ---------------------------------------------------------------- skill cards
CARDS = [
    ("AI / LLM Engineering", "RAG · agents · evaluation", "#22d3ee", "ai",
     ["OpenAI", "Anthropic", "Gemini", "Llama", "LangChain", "LangGraph", "LlamaIndex", "CrewAI",
      "Hugging Face", "PyTorch", "Embeddings", "Reranking", "Hybrid search", "Vector DBs", "Guardrails", "LLM eval"],
     "grounded · evaluated · observable"),
    ("Backend & Distributed", "microservices · event-driven", "#a78bfa", "backend",
     ["Python", "Java", "Kotlin", "Go", "FastAPI", "Spring Boot", "NestJS", "gRPC", "REST", "GraphQL",
      "Kafka", "RabbitMQ", "PostgreSQL", "Redis", "MongoDB", "Outbox", "DLQ"],
     "idempotent · resilient · consistent"),
    ("Cloud & Platform", "infrastructure · reliability", "#34d399", "cloud",
     ["AWS", "Azure", "GCP", "Kubernetes", "Helm", "Docker", "Terraform", "GitHub Actions", "GitLab CI",
      "OpenTelemetry", "Prometheus", "Grafana", "Datadog", "Vault", "SLOs"],
     "automated · observable · secure"),
    ("Frontend & Full Stack", "product UI · design systems", "#f472b6", "frontend",
     ["TypeScript", "React", "Next.js", "Angular", "Redux", "Zustand", "TanStack Query", "Tailwind",
      "Material UI", "Storybook", "D3.js", "Playwright", "Cypress", "Jest", "WCAG"],
     "accessible · fast · tested"),
]

ICONS = {
    "ai": """<circle cx="0" cy="-9" r="3.2"/><circle cx="-10" cy="5" r="3.2"/><circle cx="10" cy="5" r="3.2"/><circle cx="0" cy="12" r="2.4"/>
             <path d="M0,-6 L-8,3 M0,-6 L8,3 M-7,5 H7 M-8,7 L-1,11 M8,7 L1,11" fill="none"/>""",
    "backend": """<rect x="-12" y="-13" width="24" height="7" rx="2"/><rect x="-12" y="-3" width="24" height="7" rx="2"/>
                  <rect x="-12" y="7" width="24" height="7" rx="2"/><circle cx="-7" cy="-9.5" r="1.2"/><circle cx="-7" cy=".5" r="1.2"/><circle cx="-7" cy="10.5" r="1.2"/>""",
    "cloud": """<path d="M-11,9 a7,7 0 0 1 0,-14 a9,9 0 0 1 17,-2 a7,7 0 0 1 5,16 z" fill="none"/><path d="M-4,4 l3,3 l6,-7" fill="none"/>""",
    "frontend": """<rect x="-13" y="-11" width="26" height="22" rx="3" fill="none"/><path d="M-13,-5 H13" fill="none"/>
                   <path d="M-5,1 l-4,3.5 l4,3.5 M5,1 l4,3.5 l-4,3.5" fill="none"/>""",
}


def make_skills():
    W, H = 1000, 540
    cw, ch, gap = 484, 252, 16
    css = [
        "@keyframes run{to{stroke-dashoffset:-1472}}",
        "@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}",
        "@keyframes pulse{0%,100%{opacity:.55}50%{opacity:1}}",
        ".run{animation:run 7s linear infinite}.pulse{animation:pulse 2.6s ease-in-out infinite}",
        ".chip{animation:pop .5s ease-out both}",
    ]
    out = []
    for n, (title, sub, color, icon, chips, footer) in enumerate(CARDS):
        x = 8 + (n % 2) * (cw + gap)
        y = 8 + (n // 2) * (ch + gap)
        g = [f'<g transform="translate({x},{y})">']
        g.append(f'<rect width="{cw}" height="{ch}" rx="18" fill="url(#panel)" stroke="{color}" stroke-opacity=".25" stroke-width="1.5"/>')
        g.append(f'<rect width="{cw}" height="{ch}" rx="18" fill="none" stroke="{color}" stroke-width="2.5" stroke-linecap="round" '
                 f'stroke-dasharray="140 1332" class="run" filter="url(#glow)" style="animation-delay:{-n * 1.7:.1f}s"/>')
        g.append(f'<circle cx="{cw - 64}" cy="62" r="50" fill="{color}" opacity=".06"/>')
        g.append(f'<g transform="translate(42,44)"><circle r="22" fill="{color}" opacity=".12"/>'
                 f'<g class="pulse" stroke="{color}" fill="{color}" stroke-width="1.8" filter="url(#glow)">{ICONS[icon]}</g></g>')
        g.append(f'<text x="78" y="40" font-family="{SANS}" font-size="20" font-weight="700" fill="#f8fafc">{title.replace("&", "&amp;")}</text>')
        g.append(f'<text x="78" y="60" font-family="{FONT}" font-size="12" fill="{color}">{sub}</text>')
        cx, cy, row_h = 22, 86, 30
        for i, chip in enumerate(chips):
            w = len(chip) * 7.1 + 22
            if cx + w > cw - 22:
                cx, cy = 22, cy + row_h
            g.append(f'<g class="chip" style="animation-delay:{0.2 + n * 0.15 + i * 0.04:.2f}s">'
                     f'<rect x="{cx:.0f}" y="{cy}" width="{w:.0f}" height="22" rx="11" fill="{color}" fill-opacity=".1" stroke="{color}" stroke-opacity=".45"/>'
                     f'<text x="{cx + w / 2:.0f}" y="{cy + 15}" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#e2e8f0">{chip}</text></g>')
            cx += w + 8
        g.append(f'<line x1="22" y1="{ch - 34}" x2="{cw - 22}" y2="{ch - 34}" stroke="{color}" stroke-opacity=".2"/>')
        g.append(f'<text x="22" y="{ch - 14}" font-family="{FONT}" font-size="11.5" fill="#94a3b8"><tspan fill="{color}">❯</tspan> {footer}</text>')
        g.append("</g>")
        out.append("".join(g))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Skill cards: AI and LLM engineering, backend and distributed systems, cloud and platform, frontend and full stack">'
           f'<style>{"".join(css)}</style><defs>{COMMON_DEFS}</defs>{"".join(out)}</svg>')
    (ASSETS / "skills.svg").write_text(svg, encoding="utf-8")


# ---------------------------------------------------------------- architecture
COL_X0, COL_W, COL_STEP, NODE_H = 40, 104, 118, 52


def col(c):
    return COL_X0 + c * COL_STEP


def node(c, y, title, sub, color, tag=None):
    x = col(c)
    s = [f'<g><rect x="{x}" y="{y}" width="{COL_W}" height="{NODE_H}" rx="10" fill="#0f172a" stroke="{color}" stroke-width="1.4"/>',
         f'<rect x="{x}" y="{y}" width="{COL_W}" height="{NODE_H}" rx="10" fill="{color}" opacity=".07"/>']
    if tag:
        s.append(f'<rect x="{x + 8}" y="{y - 8}" width="{len(tag) * 6 + 10}" height="15" rx="7.5" fill="{color}"/>'
                 f'<text x="{x + 13}" y="{y + 3}" font-family="{FONT}" font-size="9" font-weight="700" fill="#0b1229">{tag}</text>')
    s.append(f'<text x="{x + COL_W / 2}" y="{y + 23}" text-anchor="middle" font-family="{SANS}" font-size="12.5" font-weight="700" fill="#f8fafc">{title}</text>')
    s.append(f'<text x="{x + COL_W / 2}" y="{y + 40}" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="#94a3b8">{sub}</text></g>')
    return "".join(s)


def hlink(c1, c2, y, color, label=None):
    x1, x2 = col(c1) + COL_W, col(c2)
    yy = y + NODE_H / 2
    s = (f'<line x1="{x1}" y1="{yy}" x2="{x2 - 4}" y2="{yy}" stroke="{color}" stroke-opacity=".35" stroke-width="2"/>'
         f'<line x1="{x1}" y1="{yy}" x2="{x2 - 4}" y2="{yy}" stroke="{color}" stroke-width="2" stroke-dasharray="3 9" class="flow"/>'
         f'<path d="M{x2 - 7},{yy - 4} L{x2},{yy} L{x2 - 7},{yy + 4} z" fill="{color}"/>')
    if label:
        s += f'<text x="{(x1 + x2) / 2}" y="{yy - 7}" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{color}">{label}</text>'
    return s


def vlink(c, y1, y2, color, label=None, up=False):
    x = col(c) + COL_W / 2
    a, b = (y2, y1) if up else (y1, y2)
    tip = b - 4 if not up else b + 4
    s = (f'<line x1="{x}" y1="{a}" x2="{x}" y2="{tip}" stroke="{color}" stroke-opacity=".35" stroke-width="2"/>'
         f'<line x1="{x}" y1="{a}" x2="{x}" y2="{tip}" stroke="{color}" stroke-width="2" stroke-dasharray="3 9" class="flow"/>')
    s += (f'<path d="M{x - 4},{b - 7} L{x},{b} L{x + 4},{b - 7} z" fill="{color}"/>' if not up else
          f'<path d="M{x - 4},{b + 7} L{x},{b} L{x + 4},{b + 7} z" fill="{color}"/>')
    if label:
        s += f'<text x="{x + 8}" y="{(a + b) / 2 + 3}" font-family="{FONT}" font-size="9.5" fill="{color}">{label}</text>'
    return s


def packet(cols, y, color, dur, delay=0):
    """A glowing packet that travels along a row, pausing briefly on each node."""
    yy = y + NODE_H / 2
    xs = [col(c) + COL_W / 2 for c in cols]
    n = len(xs)
    frames = []
    for i, x in enumerate(xs):
        t0 = i / n * 100
        frames.append(f"{t0:.1f}%{{transform:translate({x}px,{yy}px);opacity:{0 if i == 0 else 1}}}")
        frames.append(f"{t0 + 100 / n * 0.35:.1f}%{{transform:translate({x}px,{yy}px);opacity:1}}")
    frames.append(f"100%{{transform:translate({xs[-1]}px,{yy}px);opacity:0}}")
    name = f"pk{abs(hash((tuple(cols), y))) % 100000}"
    css = f"@keyframes {name}{{{''.join(frames)}}}.{name}{{animation:{name} {dur}s ease-in-out {delay}s infinite}}"
    svg = (f'<g class="{name}"><circle r="9" fill="{color}" opacity=".35" filter="url(#glow)"/>'
           f'<circle r="4.5" fill="#fff"/><circle r="4.5" fill="none" stroke="{color}" stroke-width="2"/></g>')
    return css, svg


def make_architecture():
    W, H = 1000, 600
    AI, BE, PL = "#22d3ee", "#a78bfa", "#34d399"
    css = ["@keyframes flow{to{stroke-dashoffset:-24}}.flow{animation:flow .9s linear infinite}",
           "@keyframes tw{0%,100%{opacity:.2}50%{opacity:.9}}.tw{animation:tw 3s ease-in-out infinite}",
           "@keyframes spin{to{transform:rotate(360deg)}}.spin{animation:spin 10s linear infinite}"]
    parts = []
    parts.append(f'<rect x="4" y="4" width="{W - 8}" height="{H - 8}" rx="22" fill="url(#panel)" stroke="#334155"/>')
    import random
    random.seed(3)
    for _ in range(40):
        parts.append(f'<circle class="tw" cx="{random.uniform(20, W - 20):.0f}" cy="{random.uniform(20, H - 20):.0f}" r="{random.choice([.7, 1, 1.3])}" '
                     f'fill="#fff" style="animation-delay:{-random.uniform(0, 3):.1f}s"/>')

    # lane 1: RAG
    A, B = 86, 182
    parts.append(f'<text x="{COL_X0}" y="58" font-family="{FONT}" font-size="12" font-weight="700" fill="{AI}" letter-spacing="2">◆ RAG · LLM PIPELINE</text>')
    rows_a = [(0, "Documents", "PDF · HTML · SQL"), (1, "Ingest · Chunk", "parse · split"),
              (2, "Embeddings", "HF · OpenAI"), (3, "Vector DB", "ANN index")]
    for c, t, s in rows_a:
        parts.append(node(c, A, t, s, AI))
    for c in range(3):
        parts.append(hlink(c, c + 1, A, AI))
    rows_b = [(0, "User query", "chat · API", None), (3, "Hybrid search", "BM25 + vectors", None),
              (4, "Rerank", "cross-encoder", None), (5, "LLM + tools", "LangGraph", "AGENT"),
              (6, "Guardrails", "evals · PII", None), (7, "Answer", "cited · JSON", None)]
    for c, t, s, tag in rows_b:
        parts.append(node(c, B, t, s, AI, tag))
    parts.append(hlink(0, 3, B, AI, "embed query"))
    for c in range(3, 7):
        parts.append(hlink(c, c + 1, B, AI))
    parts.append(vlink(3, A + NODE_H, B, AI, "top-k"))
    for cols, y, d, dl in [([0, 1, 2, 3], A, 5, 0), ([0, 3, 4, 5, 6, 7], B, 6, 1.2)]:
        c, s = packet(cols, y, AI, d, dl)
        css.append(c)
        parts.append(s)

    # lane 2: event-driven backend
    C, D = 318, 414
    parts.append(f'<text x="{COL_X0}" y="290" font-family="{FONT}" font-size="12" font-weight="700" fill="{BE}" letter-spacing="2">◆ EVENT-DRIVEN BACKEND</text>')
    rows_c = [(0, "Client", "web · mobile", None), (1, "API gateway", "REST · gRPC", "OAUTH2"),
              (2, "Service", "Spring · FastAPI", None), (3, "Outbox", "same DB tx", None),
              (4, "Kafka", "topics · streams", None), (5, "Consumers", "idempotent", None),
              (6, "Read models", "Redis · Postgres", None), (7, "Dashboard", "React · Next.js", None)]
    for c, t, s, tag in rows_c:
        parts.append(node(c, C, t, s, BE, tag))
    for c in range(7):
        parts.append(hlink(c, c + 1, C, BE))
    parts.append(node(5, D, "Dead letters", "retry · alert", "#f472b6"))
    parts.append(node(4, D, "Replay", "backfill · fix", "#f472b6"))
    parts.append(vlink(5, C + NODE_H, D, "#f472b6", "on failure"))
    lx1, lx2, ly = col(5), col(4) + COL_W, D + NODE_H / 2
    parts.append(f'<line x1="{lx1}" y1="{ly}" x2="{lx2 + 4}" y2="{ly}" stroke="#f472b6" stroke-opacity=".35" stroke-width="2"/>'
                 f'<line x1="{lx1}" y1="{ly}" x2="{lx2 + 4}" y2="{ly}" stroke="#f472b6" stroke-width="2" stroke-dasharray="3 9" class="flow"/>'
                 f'<path d="M{lx2 + 7},{ly - 4} L{lx2},{ly} L{lx2 + 7},{ly + 4} z" fill="#f472b6"/>')
    parts.append(vlink(4, C + NODE_H, D, "#f472b6", None, up=True))
    c, s = packet([0, 1, 2, 3, 4, 5, 6, 7], C, BE, 7, 0.5)
    css.append(c)
    parts.append(s)

    # platform band
    P = 506
    parts.append(f'<rect x="{COL_X0}" y="{P}" width="{col(7) + COL_W - COL_X0}" height="64" rx="14" fill="{PL}" fill-opacity=".06" stroke="{PL}" stroke-opacity=".5" stroke-dasharray="6 5"/>')
    parts.append(f'<g transform="translate({COL_X0 + 30},{P + 32})"><g class="spin" stroke="{PL}" fill="none" stroke-width="1.8">'
                 f'<path d="M0,-14 L12,-7 L12,7 L0,14 L-12,7 L-12,-7 Z"/><circle r="4"/><path d="M0,-4 V-14 M0,4 V14 M-3.5,-2 L-12,-7 M3.5,2 L12,7 M3.5,-2 L12,-7 M-3.5,2 L-12,7"/></g></g>')
    parts.append(f'<text x="{COL_X0 + 58}" y="{P + 27}" font-family="{FONT}" font-size="12" font-weight="700" fill="{PL}" letter-spacing="2">PLATFORM</text>')
    parts.append(f'<text x="{COL_X0 + 58}" y="{P + 46}" font-family="{FONT}" font-size="10.5" fill="#94a3b8">runs everything above</text>')
    x = COL_X0 + 250
    for chip in ["Kubernetes", "Terraform", "CI/CD", "OpenTelemetry", "Prometheus", "Grafana", "Vault"]:
        w = len(chip) * 7 + 20
        parts.append(f'<rect x="{x}" y="{P + 21}" width="{w}" height="22" rx="11" fill="{PL}" fill-opacity=".12" stroke="{PL}" stroke-opacity=".5"/>'
                     f'<text x="{x + w / 2}" y="{P + 36}" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#e2e8f0">{chip}</text>')
        x += w + 8

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="Architecture: a RAG and LLM pipeline and an event-driven backend running on a cloud platform">'
           f'<style>{"".join(css)}</style><defs>{COMMON_DEFS}</defs>{"".join(parts)}</svg>')
    (ASSETS / "architecture.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    ASSETS.mkdir(exist_ok=True)
    make_skills()
    make_architecture()
    print("wrote assets/skills.svg and assets/architecture.svg")
