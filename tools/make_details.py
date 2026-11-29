"""Draw the "More detail by area" cards for the README (one animated SVG per area).

Each area is a card: its groups are rows, and every skill is a chip. Chips wrap automatically, so
adding skills or groups to AREAS is all it takes to extend it.

Run:  python tools/make_details.py   -> assets/detail-<slug>.svg
"""
import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SANS = "-apple-system,Segoe UI,Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

# (slug, emoji, title, accent, [(group, [skills])])
AREAS = [
    ("ai", "🤖", "AI / LLM", "#22d3ee", [
        ("RAG & retrieval", ["document ingestion", "document processing", "chunking strategies", "embeddings",
                             "hybrid search", "reranking", "vector databases", "retrieval evaluation"]),
        ("Agents & orchestration", ["LangGraph workflows", "tool integration", "structured outputs", "prompt design",
                                    "async processing"]),
        ("Quality & safety", ["LLM evaluation", "guardrails", "hallucination testing", "tracing & observability",
                              "privacy", "access control", "secure document retrieval", "latency & cost optimization"]),
    ]),
    ("backend", "⚙️", "Backend & Distributed Systems", "#a78bfa", [
        ("Services & APIs", ["REST", "gRPC", "GraphQL", "OpenAPI", "API versioning", "service boundaries", "OAuth2 / OIDC"]),
        ("Event-driven", ["Kafka", "Kafka Streams", "RabbitMQ", "CDC", "outbox pattern", "event replay",
                          "dead-letter queues", "backpressure"]),
        ("Reliability", ["scalability", "fault tolerance", "consistency", "distributed transactions",
                         "high availability", "load testing", "performance tuning"]),
    ]),
    ("cloud", "☁️", "Cloud & Platform", "#34d399", [
        ("Infrastructure as code", ["Terraform modules", "CloudFormation", "Helm", "automated provisioning",
                                    "state management"]),
        ("Delivery", ["CI/CD pipeline design", "release strategies", "deployment controls", "rollback procedures"]),
        ("Operations", ["OpenTelemetry", "Prometheus", "Grafana", "Datadog", "ELK", "SLIs / SLOs", "error budgets",
                        "incident management", "disaster recovery"]),
        ("Security", ["IAM", "least privilege", "HashiCorp Vault", "secrets management", "cloud networking"]),
    ]),
    ("frontend", "🌐", "Frontend & Full Stack", "#fbbf24", [
        ("Apps", ["React", "Next.js (SSR / SSG)", "Angular", "TypeScript", "Redux Toolkit", "Zustand", "TanStack Query"]),
        ("UI systems", ["Material UI", "Tailwind CSS", "Storybook", "design tokens", "WCAG accessibility"]),
        ("Quality", ["Playwright", "Cypress", "Jest", "React Testing Library", "Core Web Vitals",
                     "rendering performance"]),
    ]),
]

W = 1000
PAD = 26
LABEL_W = 230            # left column with the group name
CHIP_X0 = PAD + LABEL_W + 18
CHIP_X1 = W - PAD - 16
CHIP_H, CHIP_GAP_X, CHIP_GAP_Y = 30, 8, 10
HEADER_H = 78


def chip_w(text):
    return round(len(text) * 7.6 + 32)


def build(slug, emoji, title, color, groups):
    rows, css = [], []
    y = HEADER_H
    n = 0
    for gi, (group, skills) in enumerate(groups):
        # flow chips into lines
        lines, line, x = [], [], CHIP_X0
        for s in skills:
            w = chip_w(s)
            if line and x + w > CHIP_X1:
                lines.append(line)
                line, x = [], CHIP_X0
            line.append((s, x, w))
            x += w + CHIP_GAP_X
        lines.append(line)
        gh = len(lines) * CHIP_H + (len(lines) - 1) * CHIP_GAP_Y
        row_h = gh + 28

        # group row background + label
        rows.append(f'<rect x="{PAD}" y="{y}" width="{W - 2 * PAD}" height="{row_h}" rx="14" fill="#0f172a" '
                    f'fill-opacity=".75" stroke="{color}" stroke-opacity=".18"/>')
        rows.append(f'<rect x="{PAD}" y="{y + 12}" width="4" height="{row_h - 24}" rx="2" fill="{color}"/>')
        ly = y + row_h / 2
        rows.append(f'<text x="{PAD + 22}" y="{ly + 5}" font-family="{SANS}" font-size="15" font-weight="700" '
                    f'fill="#e2e8f0">{html.escape(group)}</text>')
        rows.append(f'<text x="{PAD + LABEL_W - 4}" y="{ly + 4}" text-anchor="end" font-family="{MONO}" font-size="11" '
                    f'fill="{color}" fill-opacity=".8">{len(skills):02d}</text>')
        # connector from label to chips
        rows.append(f'<path class="flow" d="M{PAD + LABEL_W + 2},{ly} H{CHIP_X0 - 4}" stroke="{color}" '
                    f'stroke-width="2" stroke-dasharray="3 4" opacity=".7"/>')

        cy = y + 14
        for line in lines:
            for s, x, w in line:
                delay = 0.15 + n * 0.045
                css.append(f".c{n}{{animation:pop .5s ease-out {delay:.2f}s both}}")
                rows.append(f'<g class="c{n}"><rect x="{x}" y="{cy}" width="{w}" height="{CHIP_H}" rx="15" '
                            f'fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".55"/>'
                            f'<circle cx="{x + 14}" cy="{cy + CHIP_H / 2}" r="3" fill="{color}"/>'
                            f'<text x="{x + 24}" y="{cy + 20}" font-family="{SANS}" font-size="13" '
                            f'fill="#e2e8f0">{html.escape(s)}</text></g>')
                n += 1
            cy += CHIP_H + CHIP_GAP_Y
        y += row_h + 10

    H = y + PAD - 10
    total = sum(len(s) for _, s in groups)
    css.append("@keyframes pop{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}")
    css.append("@keyframes dash{to{stroke-dashoffset:-140}}.border{animation:dash 6s linear infinite}")
    css.append("@keyframes flow{to{stroke-dashoffset:-14}}.flow{animation:flow 1s linear infinite}")
    css.append("@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.9}}.pulse{animation:pulse 3s ease-in-out infinite}")

    header = (
        f'<circle class="pulse" cx="{W - 70}" cy="40" r="46" fill="url(#halo)"/>'
        f'<text x="{PAD + 4}" y="50" font-size="28">{emoji}</text>'
        f'<text x="{PAD + 48}" y="49" font-family="{SANS}" font-size="24" font-weight="800" fill="{color}">'
        f'{html.escape(title)}</text>'
        f'<text x="{W - PAD - 4}" y="48" text-anchor="end" font-family="{MONO}" font-size="12" fill="#94a3b8">'
        f'{len(groups)} groups · {total} skills</text>')

    alt = f"{title}: " + "; ".join(f"{g}: " + ", ".join(s) for g, s in groups)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="{html.escape(alt)}"><style>{"".join(css)}</style><defs>'
           f'<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b1229"/>'
           f'<stop offset="1" stop-color="#140f2e"/></linearGradient>'
           f'<radialGradient id="halo"><stop offset="0" stop-color="{color}" stop-opacity=".35"/>'
           f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient></defs>'
           f'<rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="url(#bg)" stroke="#1e293b"/>'
           f'<rect class="border" x="2" y="2" width="{W - 4}" height="{H - 4}" rx="20" fill="none" stroke="{color}" '
           f'stroke-width="1.6" stroke-dasharray="90 50" opacity=".55"/>'
           f'{header}{"".join(rows)}</svg>')
    out = ROOT / "assets" / f"detail-{slug}.svg"
    out.write_text(svg, encoding="utf-8")
    return out


if __name__ == "__main__":
    for area in AREAS:
        print("wrote", build(*area).relative_to(ROOT))
