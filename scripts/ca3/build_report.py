#!/usr/bin/env python3
"""Build the MandiSync CA3 report as HTML and PDF.

The report combines the CA2 project-report structure (chapters, tables,
diagrams, contributions) with the CAP-227 CA3 evidence format (live application
screenshots and a metadata summary).

Run:
    /tmp/opencode/ca3venv/bin/python scripts/ca3/build_report.py
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "ca3"
ASSETS = OUT_DIR / "assets"
SHOTS = ASSETS / "screenshots"
DIAGRAMS = ASSETS / "diagrams"
HTML_PATH = OUT_DIR / "MandiSync_CA3_Report.html"
COVER_PATH = OUT_DIR / "_cover.html"
COVER_PDF = OUT_DIR / "_cover.pdf"
BODY_PDF = OUT_DIR / "_body.pdf"

CHROME = "/home/norissa/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"

SKIP_DIRS = {"node_modules", ".next", ".git", ".taste-skill", "docs", "data"}
CODE_GROUPS = [
    ("Root configuration and project metadata", [
        "package.json", "next.config.ts", "tsconfig.json",
        "tailwind.config.ts", "postcss.config.mjs", "eslint.config.mjs",
        "prisma.config.ts", ".env.example", "README.md",
    ]),
    ("Application routes and pages (src/app)", []),
    ("Feature components (src/features)", []),
    ("Server modules (src/server)", []),
    ("Shared modules (src/shared)", []),
    ("Route protection", ["src/proxy.ts"]),
    ("Database schema and migrations (prisma)", []),
    ("ESP32 firmware and hardware documentation (hardware)", []),
    ("Utility scripts (scripts)", []),
    ("Public static assets (public, text only)", []),
]


def esc(text: str) -> str:
    return html.escape(text, quote=False)


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return path.read_text(encoding="latin-1")


def collect_files() -> list[tuple[str, list[Path]]]:
    root_files = {name: ROOT / name for name in CODE_GROUPS[0][1] if (ROOT / name).exists()}
    groups: list[tuple[str, list[Path]]] = []
    groups.append((CODE_GROUPS[0][0], list(root_files.values())))

    selectors = {
        "src/app": lambda p: p.is_file() and p.suffix in {".ts", ".tsx", ".css"},
        "src/features": lambda p: p.is_file() and p.suffix in {".ts", ".tsx", ".css"},
        "src/server": lambda p: p.is_file() and p.suffix in {".ts", ".tsx"},
        "src/shared": lambda p: p.is_file() and p.suffix in {".ts", ".tsx"},
    }
    for folder, pred in selectors.items():
        files = sorted(p for p in (ROOT / folder).rglob("*") if pred(p))
        groups.append((f"{folder} ({len(files)} files)", files))

    groups.append(("Route protection", [ROOT / "src/proxy.ts"]))

    prisma = sorted(
        p for p in (ROOT / "prisma").rglob("*")
        if p.is_file() and p.suffix in {".prisma", ".sql", ".toml"}
    )
    groups.append(("Database schema and migrations (prisma)", prisma))

    hardware = sorted(
        p for p in (ROOT / "hardware").rglob("*")
        if p.is_file() and p.suffix in {".ino", ".h", ".md", ".py", ".sh"}
    )
    groups.append(("ESP32 firmware and hardware documentation (hardware)", hardware))

    scripts = sorted(
        p for p in (ROOT / "scripts").glob("*")
        if p.is_file() and p.suffix in {".ts", ".js", ".py", ".sh"}
    )
    groups.append(("Utility scripts (scripts)", scripts))

    public = sorted(
        p for p in (ROOT / "public").rglob("*")
        if p.is_file() and p.suffix in {".js", ".css", ".html", ".json", ".svg"}
    )
    groups.append(("Public static assets (public, text only)", public))

    return [(title, [f for f in files if f.exists()]) for title, files in groups]


def code_listing(files: list[tuple[str, list[Path]]]) -> tuple[str, int, int]:
    total_lines = 0
    total_files = 0
    parts = [
        '<p class="lead">The listing below is the complete source of the CA3 build. Generated folders '
        '(<code>node_modules</code>, <code>.next</code>), editor state and secrets are excluded. '
        'Environment values are shown only through <code>.env.example</code>.</p>'
    ]
    for title, group_files in files:
        if not group_files:
            continue
        parts.append(f'<h2 class="code-group">{esc(title)}</h2>')
        for path in group_files:
            text = read_text(path)
            raw = path.read_bytes()
            lines = text.count("\n") + (0 if text.endswith("\n") else 1)
            total_lines += lines
            total_files += 1
            rel = path.relative_to(ROOT).as_posix()
            size = human_size(len(raw))
            parts.append(
                '<div class="file">'
                f'<div class="file-head"><span class="file-path">{esc(rel)}</span>'
                f'<span class="file-meta">{size} · {lines} lines</span></div>'
                f'<pre class="code">{esc(text.rstrip())}</pre></div>'
            )
    return "\n".join(parts), total_files, total_lines


def human_size(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f} MB"
    if size >= 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size} B"


def table(headers: list[str], rows: list[tuple], cls: str = "", widths: list[str] | None = None) -> str:
    cols = ""
    if widths:
        cols = "<colgroup>" + "".join(f'<col style="width:{w}">' for w in widths) + "</colgroup>"
    head = "".join(f"<th>{esc(str(h))}</th>" for h in headers)
    body = []
    for row in rows:
        cells = "".join(f"<td>{esc(str(v))}</td>" for v in row)
        body.append(f"<tr>{cells}</tr>")
    return (
        f'<table class="tbl {cls}">{cols}<thead><tr>{head}</tr></thead>'
        f"<tbody>{''.join(body)}</tbody></table>"
    )


def figure(src: Path, caption: str, cls: str = "", number: str = "") -> str:
    rel = src.relative_to(OUT_DIR).as_posix()
    label = f'<span class="fig-no">{esc(number)}</span> ' if number else ""
    return (
        f'<figure class="fig {cls}"><img src="{rel}" alt="{esc(caption)}">'
        f'<figcaption>{label}{esc(caption)}</figcaption></figure>'
    )


def build_cover(member: dict) -> str:
    rows = (
        f'<div class="row"><span class="name">{esc(member["name"])}</span>'
        f'<span class="sep">-</span><span class="reg">{esc(member["reg"])}</span></div>'
    )
    regs = member["reg"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>MandiSync CA3 Cover</title>
<style>
@page {{ size: A4; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; font-family: "Liberation Serif", "Times New Roman", serif; color: #111827; background: #ffffff; }}
.page {{ width: 210mm; height: 297mm; padding: 22mm 20mm 18mm; position: relative; }}
.course-line {{ font-family: "Liberation Sans", sans-serif; font-size: 8.5pt; color: #4b5563; text-align: right; letter-spacing: .04em; }}
.report {{ margin-top: 12mm; font-size: 13pt; font-weight: 700; letter-spacing: .01em; }}
.on {{ margin-top: 3mm; font-size: 10.5pt; }}
.title {{ margin-top: 3mm; font-size: 11.5pt; font-weight: 700; line-height: 1.45; max-width: 160mm; }}
.submitted {{ margin-top: 20mm; text-align: center; font-size: 11pt; }}
.names {{ margin: 3mm auto 0; display: table; border-collapse: collapse; }}
.row {{ display: table-row; font-size: 11pt; line-height: 2.05; }}
.row span {{ display: table-cell; }}
.row .name {{ text-align: right; padding-right: 1.5mm; }}
.row .sep {{ padding: 0 1mm; }}
.row .reg {{ text-align: left; font-variant-numeric: tabular-nums; }}
.regs {{ margin-top: 3mm; text-align: center; font-size: 10pt; font-weight: 700; }}
.supervision {{ margin-top: 8mm; text-align: center; font-size: 10.5pt; }}
.supervisor {{ margin-top: 1.5mm; text-align: center; font-size: 11pt; font-weight: 700; }}
.logo {{ margin: 10mm auto 0; display: block; width: 72mm; }}
.university {{ margin-top: 7mm; text-align: center; font-size: 11.5pt; font-weight: 700; letter-spacing: .02em; }}
.session {{ margin-top: 2.5mm; text-align: center; font-size: 11pt; font-style: italic; }}
.footer {{ position: absolute; left: 20mm; right: 20mm; bottom: 12mm; border-top: 0.6px solid #d1d5db; padding-top: 3mm; text-align: center; font-family: "Liberation Sans", sans-serif; font-size: 7.8pt; color: #4b5563; line-height: 1.7; }}
</style></head>
<body><div class="page">
  <p class="course-line">{esc(C.META["course"])} · {esc(C.META["assessment"])}</p>
  <p class="report">PROJECT REPORT</p>
  <p class="on">on</p>
  <p class="title">Project Title: {esc(C.META["title"])}</p>

  <p class="submitted">Submitted by</p>
  <div class="names">{rows}</div>
  <p class="regs">Registration No.: {esc(regs)}</p>

  <p class="supervision">Under the Supervision of</p>
  <p class="supervisor">{esc(C.META["supervisor"])}</p>

  <img class="logo" src="assets/lpu-logo.jpeg" alt="Lovely Professional University">
  <p class="university">LOVELY PROFESSIONAL UNIVERSITY PUNJAB</p>
  <p class="session">{esc(C.META["semester"])}</p>

  <p class="footer">Live application: {esc(C.META["live_url"])}<br>Repository: {esc(C.META["repo"])}</p>
</div></body></html>"""


def build_body(
    page_map: dict[str, int] | None = None,
    submitter: dict | None = None,
) -> str:
    m = C.META
    members_rows = [(str(i), x["name"], x["reg"], x["role"]) for i, x in enumerate(m["members"], 1)]
    toc_items = [
        ("toc-1", "1. Introduction and Problem Statement"),
        ("toc-2", "2. Project Planning and Timeline"),
        ("toc-3", "3. Technology Stack"),
        ("toc-4", "4. System Architecture and Workflow"),
        ("toc-5", "5. UI/UX Design and Live Screens"),
        ("toc-6", "6. Database Modelling and Design"),
        ("toc-7", "7. Security, Validation and Reliability"),
        ("toc-8", "8. Testing and Results"),
        ("toc-9", "9. Individual Contributions"),
        ("toc-10", "10. Conclusion, Limitations and Future Work"),
        ("toc-11", "11. References"),
        ("toc-12", "Appendix A — API reference"),
        ("toc-b", "Part B — Live Application Screenshots"),
        ("toc-c", "Part C — Metadata Summary"),
    ]

    def toc_row(anchor: str, title: str) -> str:
        number = ""
        if page_map and title in page_map:
            number = f'<span class="toc-page">{page_map[title]}</span>'
        return f'<li><a href="#{anchor}">{esc(title)}</a>{number}</li>'

    toc = "".join(toc_row(i, t) for i, t in toc_items)

    nav_figs = [
        ("Fig. 1", "architecture.png", "Four-tier architecture: browsers, Next.js application, ESP32 nodes and the Prisma/libSQL data layer."),
        ("Fig. 2", "workflow.png", "Booking, gate, weighing and completion workflow, including the offline LittleFS path."),
        ("Fig. 3", "er.png", "Entity-relationship model for the six Prisma tables."),
        ("Fig. 4", "navigation.png", "Screen navigation for the three roles."),
        ("Fig. 5", "gantt.png", "Planned schedule and actual milestones from the git history."),
    ]

    parts: list[str] = []
    parts.append(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{esc(m["title"])} — CA3 Report</title>
<style>
@page {{ size: A4; }}
* {{ box-sizing: border-box; }}
html {{ -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
body {{ margin: 0; font-family: "Liberation Serif", Georgia, serif; font-size: 10.4pt; line-height: 1.52; color: #1f2937; }}
h1, h2, h3, h4, .sans {{ font-family: "Liberation Sans", Arial, sans-serif; }}
h1 {{ font-size: 19pt; line-height: 1.15; color: #143d2b; margin: 0 0 5mm; padding-bottom: 2.5mm; border-bottom: 2px solid #143d2b; page-break-before: always; break-before: page; }}
h1.nobreak {{ page-break-before: auto; break-before: auto; }}
h2 {{ font-size: 13pt; color: #1e4d38; margin: 7mm 0 2.5mm; page-break-after: avoid; }}
h3 {{ font-size: 10.8pt; color: #1f2937; margin: 5mm 0 1.5mm; page-break-after: avoid; }}
p {{ margin: 0 0 3mm; text-align: justify; hyphens: auto; }}
ul, ol {{ margin: 0 0 3mm 5mm; padding-left: 4mm; }}
li {{ margin-bottom: 1.4mm; }}
code {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.6pt; background: #eef2ef; padding: 0.4mm 1mm; border-radius: 2px; }}
.lead {{ font-size: 11pt; color: #374151; }}
.small {{ font-size: 9pt; color: #4b5563; }}
.chapter-meta {{ font-size: 9pt; color: #6b7280; font-family: "Liberation Sans", sans-serif; margin: -2mm 0 5mm; }}
.note {{ background: #f0f7f2; border-left: 3.5px solid #2f6b4a; padding: 3.5mm 4mm; margin: 4mm 0; font-size: 9.6pt; page-break-inside: avoid; }}
.warn {{ background: #fdf6e7; border-left-color: #b7791f; }}
.tbl {{ width: 100%; border-collapse: collapse; margin: 3mm 0 5mm; font-family: "Liberation Sans", sans-serif; font-size: 8.2pt; line-height: 1.35; }}
.tbl th {{ background: #e7f0e9; color: #143d2b; text-align: left; padding: 2mm 2mm; border-bottom: 1.2px solid #9fbaa8; font-weight: 700; }}
.tbl td {{ padding: 1.7mm 2mm; border-bottom: 0.6px solid #d9e1db; vertical-align: top; }}
.tbl tbody tr:nth-child(even) {{ background: #fafbf9; }}
.tbl tr {{ page-break-inside: avoid; }}
.tbl.compact {{ font-size: 7.7pt; }}
.fig {{ margin: 5mm 0 6mm; page-break-inside: avoid; break-inside: avoid; text-align: center; }}
.fig img {{ max-width: 100%; height: auto; border: 1px solid #d6ddd7; border-radius: 2mm; background: #fff; }}
.fig figcaption {{ font-family: "Liberation Sans", sans-serif; font-size: 8.6pt; color: #4b5563; margin-top: 2mm; text-align: center; }}
.fig-no {{ font-weight: 700; color: #143d2b; }}
.fig.tall img {{ max-height: 228mm; width: auto; }}
.fig.medium img {{ max-width: 92%; }}
.fig.er img {{ max-height: 212mm; width: auto; max-width: 100%; }}
.fig.nav img {{ max-height: 178mm; width: auto; max-width: 100%; }}
.cover-note {{ margin-top: 6mm; font-size: 9.5pt; color: #4b5563; }}
.toc {{ list-style: none; margin: 4mm 0 0; padding: 0; font-family: "Liberation Sans", sans-serif; font-size: 10.5pt; }}
.toc li {{ padding: 2.2mm 0; border-bottom: 0.6px dotted #c7d2ca; display: flex; justify-content: space-between; align-items: baseline; gap: 5mm; }}
.toc a {{ color: #1f2937; text-decoration: none; }}
.toc a:hover {{ color: #143d2b; }}
.toc-page {{ font-variant-numeric: tabular-nums; color: #143d2b; font-weight: 700; font-size: 9.5pt; }}
.decl {{ margin-top: 12mm; font-size: 9.5pt; }}
.sig {{ margin-top: 14mm; display: flex; justify-content: space-between; font-family: "Liberation Sans", sans-serif; font-size: 9pt; }}
.sig div {{ width: 45%; border-top: 1px solid #6b7280; padding-top: 2mm; }}
.part {{ text-align: center; padding: 30mm 10mm 10mm; page-break-before: always; break-before: page; }}
.part .p-kicker {{ font-family: "Liberation Sans", sans-serif; font-size: 10pt; letter-spacing: .2em; text-transform: uppercase; color: #2f6b4a; font-weight: 700; }}
.part h1 {{ border: 0; page-break-before: auto; font-size: 30pt; margin: 4mm 0; }}
.part p {{ max-width: 140mm; margin: 0 auto; color: #4b5563; }}
.code-group {{ font-size: 12pt; margin-top: 8mm; padding: 2mm 0; border-bottom: 1px solid #c7d2ca; }}
.file {{ margin: 0 0 5mm; }}
.file-head {{ display: flex; justify-content: space-between; align-items: baseline; background: #143d2b; color: #e8f1ea; padding: 1.6mm 2.5mm; font-family: "Liberation Sans", sans-serif; font-size: 8.4pt; border-radius: 1.5mm 1.5mm 0 0; page-break-after: avoid; }}
.file-path {{ font-family: "DejaVu Sans Mono", monospace; font-size: 8.2pt; font-weight: 700; }}
.file-meta {{ color: #b8cfc0; font-size: 7.8pt; }}
pre.code {{ margin: 0; background: #f8faf8; border: 1px solid #dde5df; border-top: 0; padding: 2.2mm 2.8mm; font-family: "DejaVu Sans Mono", monospace; font-size: 6.9pt; line-height: 1.3; white-space: pre-wrap; overflow-wrap: anywhere; border-radius: 0 0 1.5mm 1.5mm; }}
.two-col {{ display: flex; gap: 6mm; }}
.two-col > div {{ flex: 1; }}
.kv {{ font-family: "Liberation Sans", sans-serif; font-size: 9pt; }}
.kv div {{ display: flex; justify-content: space-between; gap: 4mm; padding: 1.4mm 0; border-bottom: 0.6px solid #d9e1db; }}
.kv b {{ color: #143d2b; }}
.screen-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 5mm; }}
.screen-grid .fig {{ margin: 0; }}
.screen-grid .fig img {{ border-radius: 2mm; }}
.shot-block {{ page-break-inside: avoid; break-inside: avoid; page-break-after: always; break-after: page; margin-bottom: 3mm; }}
.shot-block:last-child {{ page-break-after: auto; break-after: auto; }}
.shot-block h2 {{ margin-top: 0; }}
.shot-block .fig {{ margin: 1mm 0 2mm; }}
.shot-block .fig img {{ max-width: 100%; }}
.shot-block .fig.mobile img {{ max-width: 9cm; width: 9cm; max-height: 220mm; }}
@media print {{ a {{ color: inherit; }} }}
</style></head>
<body>""")

    # ---------------- Front matter ----------------
    parts.append(f"""
<section id="toc-page">
<p class="chapter-meta" style="margin-top:0">CAP-227 · CA No. 3 · Registration No. {esc(submitter["reg"]) if submitter else "12529273"}</p>
<h1 class="nobreak" style="page-break-before:auto">Contents</h1>
<ul class="toc">{toc}</ul>
<div class="note" style="margin-top:10mm">
<strong>What this report contains.</strong> Part A is the written project report in the CA2 style:
problem, planning, technology, architecture, interface, database, security, testing and individual
contributions. Part B contains live screenshots captured from the running application on 27 November
2026. Part C records the submission metadata.
</div>
<h2 style="margin-top:12mm">Figures and tables</h2>
<div class="two-col">
<div>{''.join(f'<p class="small"><b>{n}</b> — {esc(t)}</p>' for n, _, t in [(a, b, c) for a, b, c in nav_figs])}</div>
<div><p class="small"><b>Tables</b> — role matrix, technology stack, modules, database tables,
relationships, security controls, test cases, results, contributions, limitations, future work,
API reference and submission metadata.</p></div>
</div>
</section>
""")

    # Declaration / abstract page
    parts.append(f"""
<section id="abstract">
<h1>Abstract</h1>
<p class="lead">{esc(C.ABSTRACT)}</p>
<h2>Declaration</h2>
<p>We declare that this report and the accompanying MandiSync prototype were prepared by the group
members listed in Section 9 for {esc(m["course"])} {esc(m["assessment"])}. The screenshots in Part B
were captured from the submitted build. External libraries, documentation and tools are acknowledged
in the references. Work completed by each member is recorded in Section 9.</p>
<div class="sig">
<div>Francis Masanja · 12529273<br>Group representative</div>
<div>Date: {esc(m["date"])}</div>
</div>
</section>
""")

    # ---------------- Chapter 1 ----------------
    parts.append(f"""
<section id="toc-1">
<h1>1. Introduction and Problem Statement</h1>
<p class="chapter-meta">Context, users, objectives and the boundary of the delivered prototype.</p>
<h2>1.1 Introduction</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["introduction"])}
<h2>1.2 Problem Statement</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["problem"])}
<h2>1.3 Project Objectives</h2>
<ol>{''.join(f'<li>{esc(x)}</li>' for x in C.SECTIONS["objectives"])}</ol>
<h2>1.4 Project Scope</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["scope"])}
<h2>1.5 Users and Roles</h2>
{table(["Role", "Workspace", "Routes", "What the role can do"], C.ROLE_TABLE, widths=["16%", "15%", "27%", "42%"])}
<div class="note"><strong>Least privilege.</strong> The role is stored in the JWT at sign-in. The proxy
filters both the navigation and the routes; a farmer opening <code>/admin</code> is redirected to
<code>/unauthorized</code>, and an operator receives gate, queue and settings access but not the
network overview.</div>
</section>
""")

    # ---------------- Chapter 2 ----------------
    parts.append(f"""
<section id="toc-2">
<h1>2. Project Planning and Timeline</h1>
<p class="chapter-meta">Ten phases from requirement analysis to the CA3 build.</p>
<h2>2.1 Project Development Plan</h2>
{table(["#", "Phase / task", "Planned start", "Planned end", "Actual", "Status"], C.TIMELINE,
       cls="compact", widths=["5%", "37%", "14%", "14%", "17%", "13%"])}
<p>The plan followed ten phases. Requirement analysis and the existing-system study came first,
followed by design, database modelling, frontend, backend, integration, testing and documentation.
Actual dates are taken from the repository history: the first commit landed on 6 September 2026, the
main UI and API rebuild on 18 September, the security hardening pass on 21 September, bug fixes on
29 October, and the Turso/Vercel deployment and report build on 27 November. Testing is marked
partial because the project still has no automated suite.</p>
<h2>2.2 Week-wise Schedule</h2>
{table(["Week", "Planned activities", "Expected deliverable", "Status"], C.WEEK_SCHEDULE,
       cls="compact", widths=["10%", "38%", "38%", "14%"])}
<h2>2.3 Gantt Chart</h2>
{figure(DIAGRAMS / "gantt.png", "Planned schedule and actual milestones. Diamonds mark the actual completion date reconstructed from the git history.", number="Fig. 5")}
</section>
""")

    # ---------------- Chapter 3 ----------------
    parts.append(f"""
<section id="toc-3">
<h1>3. Technology Stack</h1>
<p class="chapter-meta">One TypeScript project for the UI and API, a portable SQL data layer, and an ESP32 device tier.</p>
<h2>3.1 Selected Technologies</h2>
{table(["Layer", "Technology", "Why it is used"], C.TECH_STACK, widths=["16%", "39%", "45%"])}
<h2>3.2 Technology Justification</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["tech_justification"])}
<div class="note warn"><strong>Trade-off.</strong> Keeping the app in one Next.js project shortened
development time, but it also means the in-memory fallback, the JSON user store and the Node-only
Prisma adapter all live in the same deployment. The Turso adapter removes the database problem for
hosted use; the fallback remains for offline demonstrations only.</div>
</section>
""")

    # ---------------- Chapter 4 ----------------
    parts.append(f"""
<section id="toc-4">
<h1>4. System Architecture and Workflow</h1>
<p class="chapter-meta">Four tiers, one data layer, and a device path that never enters the browser.</p>
<h2>4.1 System Architecture</h2>
{figure(DIAGRAMS / "architecture.png", "Four-tier architecture. Browsers use HTTPS; the ESP32 nodes call the telemetry API; Prisma is the only path to the database.", number="Fig. 1")}
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["architecture"])}
<h2>4.2 Functional Modules</h2>
{table(["Module", "Responsibility", "Input", "Output"], C.MODULES, widths=["16%", "38%", "24%", "22%"])}
<h2>4.3 End-to-End Workflow</h2>
{figure(DIAGRAMS / "workflow.png", "Booking, gate, weighing and completion. A failed validation or an unknown tag stops the flow with a reason; an offline device buffers the packet for batch sync.", number="Fig. 2")}
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["workflow"])}
<h2>4.4 Runtime and Deployment View</h2>
<p>The application builds with <code>npm run build</code> and runs on Node 20 or newer. On Vercel,
<code>VERCEL_URL</code> becomes the canonical <code>NEXTAUTH_URL</code>, and the Prisma client is kept
out of the serverless bundle through <code>serverExternalPackages</code>. The demo user file is traced
into the two auth functions so sign-in still works on a read-only filesystem. Turso supplies the
durable database through <code>DATABASE_URL</code> and <code>TURSO_AUTH_TOKEN</code>. The CA3 build is deployed at
<a href="https://mandi-sync-ten.vercel.app">https://mandi-sync-ten.vercel.app</a>; its health probe
reports <code>"storage":"database"</code>, confirming that the hosted instance is reading Turso rather
than the in-memory seed. The source is published at
<a href="https://github.com/francis-masanja/MandiSync">https://github.com/francis-masanja/MandiSync</a>.</p>
</section>
""")

    # ---------------- Chapter 5 ----------------
    parts.append(f"""
<section id="toc-5">
<h1>5. UI/UX Design and Live Screens</h1>
<p class="chapter-meta">Pure Clay visual language, role-aware shell and a five-step farmer wizard.</p>
<h2>5.1 Interface Overview</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["ui_overview"])}
<h2>5.2 Screen Inventory</h2>
{table(["Screen", "Role", "Purpose"], [(s[1], s[2], s[3]) for s in C.SCREENS],
       cls="compact", widths=["26%", "14%", "60%"])}
<h2>5.3 Key Screens</h2>
<div class="screen-grid">
{figure(SHOTS / "03-landing-hero.png", "Public landing page with the queue-board preview.", number="Fig. 6")}
{figure(SHOTS / "01-login.png", "One credential form for all three roles.", number="Fig. 7")}
{figure(SHOTS / "06-farmer-1-gps.png", "Farmer step 1: My bookings and the farm-origin capture.", number="Fig. 8")}
{figure(SHOTS / "07-farmer-2-mandi.png", "Farmer step 2: mandi quota and crop selection.", number="Fig. 9")}
{figure(SHOTS / "08-farmer-3-slot.png", "Farmer step 3: one-hour window, weight, vehicle and RFID tag.", number="Fig. 10")}
{figure(SHOTS / "09-farmer-4-pass.png", "Farmer step 4: confirmed booking and its HMAC-signed QR pass.", number="Fig. 11")}
{figure(SHOTS / "15-gate-open.png", "Gate desk: signed QR verified, barrier raised, booking set to GATE_VERIFIED.", number="Fig. 12")}
{figure(SHOTS / "19-queue-completed.png", "Queue ledger: gross, tare, net and payout on one row.", number="Fig. 13")}
</div>
<h2>5.4 Navigation</h2>
{figure(DIAGRAMS / "navigation.png", "Navigation for the three roles. Settings is shared; admin inherits the gate and queue desks.", cls="nav", number="Fig. 4")}
<h2>5.5 Design and Usability Considerations</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["usability"])}
<p>All captures in this report were taken at 1440 × 1000 CSS pixels with a device scale factor of 2.
The mobile landing was captured at 390 × 844. The screenshots come from the real application with a
real SQLite database containing one booking that was created, gate-verified and weighed during the
capture run.</p>
</section>
""")

    # ---------------- Chapter 6 ----------------
    db_tables_html = []
    for idx, entity in enumerate(C.DB_TABLES, 1):
        db_tables_html.append(
            f'<h3>Table {idx}: {esc(entity["name"])} <span class="small">({esc(entity["table"])})</span></h3>'
            f'<p class="small">{esc(entity["description"])}</p>'
            + table(["Field", "Data type", "Key / constraint", "Description"], entity["fields"],
                    cls="compact", widths=["27%", "19%", "19%", "35%"])
        )
    parts.append(f"""
<section id="toc-6">
<h1>6. Database Modelling and Design</h1>
<p class="chapter-meta">Six Prisma models, foreign keys and a unique slot per booking.</p>
<h2>6.1 Database Overview</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["db_overview"])}
<h2>6.2 Entity-Relationship Model</h2>
{figure(DIAGRAMS / "er.png", "Entity-relationship model for users, mandis, slots, bookings, telemetry and tasks.", cls="er", number="Fig. 3")}
<h2>6.3 Tables and Attributes</h2>
{''.join(db_tables_html)}
<h2>6.4 Relationships and Cardinality</h2>
{table(["Entity 1", "Entity 2", "Cardinality", "Explanation"], C.RELATIONSHIPS,
       widths=["16%", "16%", "16%", "52%"])}
<h2>6.5 Data Management and Validation</h2>
{''.join(f'<p>{esc(p)}</p>' for p in C.SECTIONS["data_management"])}
<div class="note"><strong>Slot identity.</strong> The demo UI sends short ids such as
<code>slot-08</code>. In database mode the server composes the stored key as
<code>mandiId:slot-08:YYYY-MM-DD</code> and upserts it, so the same clock hour can exist at every
mandi without violating the globally unique <code>slotId</code> on bookings.</div>
</section>
""")

    # ---------------- Chapter 7 ----------------
    parts.append(f"""
<section id="toc-7">
<h1>7. Security, Validation and Reliability</h1>
<p class="chapter-meta">What is enforced today, and what is still documented as future work.</p>
<h2>7.1 Security Controls</h2>
{table(["Control", "Implementation"], C.SECURITY_TABLE, widths=["22%", "78%"])}
<h2>7.2 Session and Role Model</h2>
<p>NextAuth uses the credentials provider with a JWT session (30 days). The password is compared with
bcrypt inside a 10-second timeout. The JWT callback copies the role; the session callback exposes the
role and user id to the UI. The proxy decodes the token with <code>getToken</code> and treats a decode
failure as unauthenticated rather than a server error. API requests receive JSON 401/403 responses and
are never redirected to the login page.</p>
<h2>7.3 Input Validation and Rate Limiting</h2>
<p>Zod schemas enforce signup rules (2–80 character name, valid email, 8–72 character password),
telemetry shapes (positive weight, GROSS/TARE enum, 0–100 % moisture, ISO timestamp) and mandi query
ranges. The booking route additionally rejects missing fields and coordinates outside ±90/±180.
Rate limits are applied to signup (5/min per IP), credential submission (5/min per IP), and telemetry
(100/min per IP, 50/min per device). Responses carry <code>X-RateLimit-*</code> headers and a
<code>Retry-After</code> value.</p>
<h2>7.4 Gate-Pass HMAC</h2>
<p>Every booking receives an HMAC-SHA256 gate-pass token from <code>src/server/auth/pass.ts</code>. The
token is <code>MANDISYNC1.&lt;base64url payload&gt;.&lt;base64url signature&gt;</code>; the payload
contains the version, booking id, farmer id, slot id and issue time. The secret is
<code>MANDI_HMAC_SECRET</code> when set, otherwise <code>NEXTAUTH_SECRET</code>. Verification recomputes
the signature, compares it with <code>timingSafeEqual</code>, validates the payload shape, loads the
booking and checks that the booking, farmer and slot still match before opening the barrier. The QR
code is therefore a signed capability rather than a guessable booking id. The gate desk can verify it
by RFID, by pasting the token, or through the camera scanner.</p>
<h2>7.5 Device Protocol and Device HMAC</h2>
<p>ESP32 devices are specified to send <code>X-Device-Id</code>, <code>X-Device-Timestamp</code> and
<code>X-Device-Signature</code>, where the signature is
<code>HMAC_SHA256(secret, METHOD + "\\n" + PATH + "\\n" + TIMESTAMP + "\\n" + BODY)</code> with a
300-second clock window. The firmware already carries the fields and the protocol document, but the
server does not verify the device signature yet. This remains the largest open security item and is
repeated in the limitations.</p>
<div class="note warn"><strong>Honest status.</strong> The prototype is safe for a classroom
demonstration, not for public mandi traffic. Device authentication, a database-only user store,
distributed rate limiting and automated security tests are required before production.</div>
</section>
""")

    # ---------------- Chapter 8 ----------------
    parts.append(f"""
<section id="toc-8">
<h1>8. Testing and Results</h1>
<p class="chapter-meta">Manual end-to-end verification against the running application and a real SQLite database.</p>
<h2>8.1 Method</h2>
<p>The application was started on <code>localhost:3000</code> with a migrated SQLite file. A farmer
booking was created through the UI, the signed QR token was verified from the operator desk, and GROSS
and TARE measurements were posted to the telemetry API with the operator session. Every step was
checked in My bookings, the queue ledger and the admin overview. The screenshots in Part B were captured
during the same run, so the figures and the text refer to the same booking.</p>
<h2>8.2 Test Cases</h2>
{table(["ID", "Test", "Procedure", "Expected result", "Status"], C.TEST_CASES,
       cls="compact", widths=["6%", "19%", "32%", "33%", "10%"])}
<h2>8.3 Observed Results</h2>
{table(["Metric", "Value", "Evidence"], C.RESULTS, widths=["22%", "22%", "56%"])}
<p>The end-to-end path completed successfully. The one deliberate failure is T18: the repository has
no automated test runner, so <code>npm run test</code> does not exist. That failure is reported rather
than hidden. Three further gaps surfaced during capture and are listed in Section 10.2: the telemetry
table is not written by the weighbridge route, the Screen 5 certificate still shows sample weights, and
the camera scanner was not exercised on a physical phone.</p>
<h2>8.4 Visual Evidence</h2>
<div class="screen-grid">
{figure(SHOTS / "14-gate-idle.png", "Gate desk before a scan.", number="Fig. 14")}
{figure(SHOTS / "16-queue-after-gate.png", "Queue after gate verification.", number="Fig. 15")}
{figure(SHOTS / "17-admin-overview.png", "Admin overview before the weighment is completed.", number="Fig. 16")}
{figure(SHOTS / "21-admin-after.png", "Admin overview after completion.", number="Fig. 17")}
</div>
</section>
""")

    # ---------------- Chapter 9 ----------------
    contrib_rows = [(str(i), x[0], x[1], x[2], x[3]) for i, x in enumerate(C.CONTRIBUTIONS, 1)]
    detail = []
    for i, (name, reg, role, work, evidence) in enumerate(C.CONTRIBUTIONS, 1):
        detail.append(
            f'<h3>9.{i} {esc(name)} ({esc(reg)}) — {esc(role)}</h3>'
            f'<p><strong>Work completed.</strong> {esc(work)}.</p>'
            f'<p class="small"><strong>Main evidence.</strong> <code>{esc(evidence)}</code></p>'
        )
    parts.append(f"""
<section id="toc-9">
<h1>9. Individual Contributions</h1>
<p class="chapter-meta">Five members, one integrated prototype.</p>
{table(["#", "Student", "Registration", "Role", "Contribution"], contrib_rows,
       cls="compact", widths=["5%", "17%", "13%", "19%", "46%"])}
{''.join(detail)}
<div class="note"><strong>Shared work.</strong> All members reviewed the final report, tested the
flow on their own machine and agreed on the limitations listed in Section 10.2. The commit history is
the primary evidence for integration and release work.</div>
</section>
""")

    # ---------------- Chapter 10 ----------------
    parts.append(f"""
<section id="toc-10">
<h1>10. Conclusion, Limitations and Future Work</h1>
<h2>10.1 Conclusion</h2>
{''.join(f'<p>{esc(p)}</p>' for p in [
        "MandiSync now carries one booking record from the farmer's slot reservation to the gate, the weighbridge and the payout. The prototype includes a public landing page, farmer signup and login, a five-step booking wizard with a signed QR pass, a server-fed bookings list, an RFID/QR gate desk with a camera scanner, a live queue ledger, an administrator overview, a six-table Prisma model, a validated REST API, a role-aware proxy and an ESP32 hardware tree with a documented protocol.",
        "The CA3 build also closes the gap between the classroom demo and a deployable configuration: gate passes are signed and verified with HMAC-SHA256, the same Prisma schema runs on SQLite locally and Turso when hosted, the Vercel configuration is in place, and the report captures the complete flow against a real database. The project is still a prototype, not a commercial product: device signatures, automated tests, live receipt rendering, telemetry persistence and distributed rate limiting remain open. Those gaps are explicit, which makes the next phase a hardening exercise rather than a redesign.",
    ])}
<h2>10.2 Limitations</h2>
{table(["Area", "Limitation"], C.LIMITATIONS, widths=["24%", "76%"])}
<h2>10.3 Future Enhancements</h2>
{table(["Area", "Next step"], C.FUTURE, widths=["22%", "78%"])}
</section>
""")

    # ---------------- Chapter 11 ----------------
    parts.append(f"""
<section id="toc-11">
<h1>11. References</h1>
<ol>{''.join(f'<li style="margin-bottom:2.2mm">{esc(r)}</li>' for r in C.REFERENCES)}</ol>
<h2>Appendix A — API reference</h2>
{table(["Method", "Path", "Purpose"], C.API_ENDPOINTS, cls="compact",
       widths=["10%", "36%", "54%"])}
<h2>Appendix B — Sample telemetry packet</h2>
<pre class="code" style="border:1px solid #dde5df;border-radius:1.5mm;font-size:8pt">{esc('''POST /api/v1/telemetry/weighbridge
Content-Type: application/json

{
  "booking_id": "052ec780-bb4a-4f96-9427-00f677e94b01",
  "rfid_tag": "UHF-TAG-771920",
  "weight_kg": 6450,
  "measurement_type": "GROSS",
  "moisture_percentage": 11.8,
  "device_id": "SCALE-01",
  "source": "LIVE_SENSOR_ADC"
}

Response 200

{
  "success": true,
  "booking": { "status": "WEIGHED_GROSS" },
  "message": "GROSS weight of 6450kg successfully recorded.",
  "timestamp": "2026-11-27T07:20:00.000Z"
}''')}</pre>
<h2>Appendix C — Glossary</h2>
<table class="tbl compact">
<tbody>
<tr><td><b>APMC</b></td><td>Agricultural Produce Market Committee; the regulated mandi authority.</td></tr>
<tr><td><b>Mandi</b></td><td>A regulated wholesale market where farmers bring produce for weighing and sale.</td></tr>
<tr><td><b>Slot</b></td><td>A one-hour arrival window that a farmer books at a mandi.</td></tr>
<tr><td><b>RFID / UHF</b></td><td>Radio-frequency identification; the gate node reads a UHF vehicle tag.</td></tr>
<tr><td><b>Gross / tare / net</b></td><td>Laden weight, empty weight, and the difference used for payout.</td></tr>
<tr><td><b>HX711</b></td><td>24-bit load-cell amplifier used by the scale node.</td></tr>
<tr><td><b>LittleFS</b></td><td>Flash filesystem on the ESP32 used to buffer packets while offline.</td></tr>
<tr><td><b>HMAC</b></td><td>Hash-based message authentication code used to sign device requests.</td></tr>
<tr><td><b>RBAC</b></td><td>Role-based access control: farmer, operator and administrator.</td></tr>
<tr><td><b>libSQL / Turso</b></td><td>SQLite-compatible database engine and its hosted service.</td></tr>
</tbody></table>
</section>
""")

    # ---------------- Part B: live screenshots ----------------
    shots_html = []
    for i, (filename, title, role, description) in enumerate(C.SCREENS, 1):
        path = SHOTS / filename
        if not path.exists():
            continue
        cls = "mobile" if filename == "05-landing-mobile.png" else "tall" if filename == "20-settings-logs.png" else ""
        shots_html.append(
            f'<div class="shot-block"><h2>{i}. {esc(title)} <span class="small">— {esc(role)}</span></h2>'
            f'<p class="small">{esc(description)}</p>'
            + figure(path, f"{title}.", cls=cls, number=f"Fig. B{i}")
            + "</div>"
        )
    parts.append(f"""
<section id="toc-b" class="part">
<p class="p-kicker">Part B</p>
<h1>Live Application Screenshots</h1>
<p>Every screen was captured from the running build on 27 November 2026, after the flow in Section 8
was completed. The browser was driven at 1440 × 1000 (2× scale); the mobile landing used 390 × 844.</p>
</section>
<section>
<h1>Screens</h1>
{''.join(shots_html)}
</section>
""")

    # ---------------- Part C: metadata ----------------
    parts.append(f"""
<section id="toc-c">
<h1>Part C — Metadata Summary</h1>
<table class="tbl">
<tbody>
<tr><td style="width:34%"><b>Project title</b></td><td>{esc(m["title"])}</td></tr>
<tr><td><b>Course code</b></td><td>{esc(m["course"])}</td></tr>
<tr><td><b>Assessment</b></td><td>{esc(m["assessment"])}</td></tr>
<tr><td><b>Submitted by</b></td><td>{esc(submitter["name"] + " — " + submitter["reg"]) if submitter else "MandiSync group"}</td></tr>
<tr><td><b>Registration numbers</b></td><td>{esc(', '.join(x["reg"] for x in m["members"]))}</td></tr>
<tr><td><b>Group members</b></td><td>{esc('; '.join(x["name"] + ' — ' + x["reg"] for x in m["members"]))}</td></tr>
<tr><td><b>Supervisor</b></td><td>{esc(m["supervisor"])}</td></tr>
<tr><td><b>University</b></td><td>{esc(m["university"])}</td></tr>
<tr><td><b>Session</b></td><td>{esc(m["semester"])}</td></tr>
<tr><td><b>Live application</b></td><td>{esc(m["live_url"])}</td></tr>
<tr><td><b>Repository</b></td><td>{esc(m["repo"])}</td></tr>
<tr><td><b>Application stack</b></td><td>Next.js 16.3.5 · React 19.3 · TypeScript 5.9 · Tailwind CSS 4.1 · NextAuth 4.24 · Prisma 7.10 · SQLite/libSQL (Turso)</td></tr>
<tr><td><b>Hardware</b></td><td>ESP32 gate node (UHF RFID + relay) and scale node (HX711), LittleFS offline buffer</td></tr>
<tr><td><b>Screenshots</b></td><td>{len([s for s in C.SCREENS if (SHOTS / s[0]).exists()])} live captures (Part B)</td></tr>
<tr><td><b>Report date</b></td><td>{esc(m["date"])}</td></tr>
</tbody></table>
<div class="note" style="margin-top:8mm"><strong>Submission copy.</strong> This PDF is the individual
submission of {esc(submitter["name"] + " (" + submitter["reg"] + ")") if submitter else "the MandiSync group"}.
The cover and footer name the submitter; the project content, figures and screenshots are shared
by the whole group.</div>
<div class="sig" style="margin-top:24mm">
<div>{esc(submitter["name"] + " · " + submitter["reg"]) if submitter else "MandiSync group"}<br>For the MandiSync group</div>
<div>{esc(m["date"])}</div>
</div>
</section>
</body></html>""")

    return "\n".join(parts)


CSS_EXTRA = ""


def footer_for(member: dict) -> str:
    return (
        '<div style="width:100%; font-family: Liberation Sans, Arial, sans-serif; font-size:7.5pt;'
        ' color:#6b7280; padding:0 14mm; display:flex; justify-content:space-between;">'
        f'<span>MandiSync · CAP-227 · CA No. 3 · Registration No. {esc(member["reg"])}</span>'
        '<span>Page <span class="pageNumber"></span> of <span class="totalPages"></span></span>'
        "</div>"
    )


def render_pdfs(html_path: Path, cover_path: Path, member: dict, body_out: Path, cover_out: Path) -> None:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:  # pragma: no cover
        raise SystemExit("playwright is required: pip install playwright") from exc

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])

        cover_page = browser.new_page()
        cover_page.goto(cover_path.as_uri(), wait_until="load")
        cover_page.wait_for_timeout(400)
        cover_page.pdf(path=str(cover_out), format="A4", print_background=True,
                       margin={"top": "0", "right": "0", "bottom": "0", "left": "0"})
        cover_page.close()

        page = browser.new_page()
        page.goto(html_path.as_uri(), wait_until="load", timeout=180_000)
        page.wait_for_timeout(1500)
        page.pdf(
            path=str(body_out),
            format="A4",
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=footer_for(member),
            margin={"top": "17mm", "right": "15mm", "bottom": "17mm", "left": "15mm"},
            prefer_css_page_size=False,
        )
        page.close()
        browser.close()


def locate_pages(pdf: Path) -> dict[str, int]:
    """Find the body page number of each chapter from the rendered PDF text."""
    import re
    from pypdf import PdfReader

    targets = [
        ("1. Introduction and Problem Statement", "1. Introduction and Problem Statement"),
        ("2. Project Planning and Timeline", "2. Project Planning and Timeline"),
        ("3. Technology Stack", "3. Technology Stack"),
        ("4. System Architecture and Workflow", "4. System Architecture and Workflow"),
        ("5. UI/UX Design and Live Screens", "5. UI/UX Design and Live Screens"),
        ("6. Database Modelling and Design", "6. Database Modelling and Design"),
        ("7. Security, Validation and Reliability", "7. Security, Validation and Reliability"),
        ("8. Testing and Results", "8. Testing and Results"),
        ("9. Individual Contributions", "9. Individual Contributions"),
        ("10. Conclusion, Limitations and Future Work", "10. Conclusion, Limitations and Future Work"),
        ("11. References", "11. References"),
        ("Appendix A — API reference", "Appendix A — API reference"),
        ("Part B — Live Application Screenshots", "Live Application Screenshots"),
        ("Part C — Metadata Summary", "Part C — Metadata Summary"),
    ]

    def norm(text: str) -> str:
        return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()

    reader = PdfReader(str(pdf))
    pages = [norm(page.extract_text() or "") for page in reader.pages]
    result: dict[str, int] = {}
    for target, search in targets:
        needle = norm(search)
        # Skip the contents pages (body pages 1–2) while searching.
        for index, text in enumerate(pages):
            if index < 2:
                continue
            if needle and needle in text:
                result[target] = index + 1
                break
    return result


def merge_pair(cover_pdf: Path, body_pdf: Path, out_pdf: Path, member: dict) -> None:
    from pypdf import PdfWriter

    writer = PdfWriter()
    writer.append(str(cover_pdf))
    writer.append(str(body_pdf))
    writer.add_metadata({
        "/Title": f"{C.META['title']} — CA3 Report",
        "/Author": member["name"],
        "/Subject": f"CAP-227 Continuous Assessment No. 3 — {member['name']} ({member['reg']})",
        "/Creator": "MandiSync report builder",
    })
    with out_pdf.open("wb") as fh:
        writer.write(fh)
    print(f"wrote {out_pdf}")


def main() -> int:
    members = C.META["members"]
    first = members[0]

    # Pass 1: render the first member's copy to discover chapter page numbers.
    body_html = build_body(submitter=first)
    HTML_PATH.write_text(body_html, encoding="utf-8")
    COVER_PATH.write_text(build_cover(first), encoding="utf-8")
    render_pdfs(HTML_PATH, COVER_PATH, first, BODY_PDF, COVER_PDF)
    page_map = locate_pages(BODY_PDF)
    print(f"located {len(page_map)} of 14 chapter targets")

    # Pass 2: one individual submission per member. The body is shared, but the
    # cover, footer and metadata name only the submitter.
    for member in members:
        safe = member["name"].replace(" ", "_")
        tag = member["reg"]
        body_html_path = OUT_DIR / f"_body_{tag}.html"
        cover_html_path = OUT_DIR / f"_cover_{tag}.html"
        body_pdf_path = OUT_DIR / f"_body_{tag}.pdf"
        cover_pdf_path = OUT_DIR / f"_cover_{tag}.pdf"
        target = OUT_DIR / f"MandiSync_CA3_Report_{tag}_{safe}.pdf"

        body_html_path.write_text(build_body(page_map, member), encoding="utf-8")
        cover_html_path.write_text(build_cover(member), encoding="utf-8")
        render_pdfs(body_html_path, cover_html_path, member, body_pdf_path, cover_pdf_path)
        merge_pair(cover_pdf_path, body_pdf_path, target, member)

        body_html_path.unlink(missing_ok=True)
        cover_html_path.unlink(missing_ok=True)
        body_pdf_path.unlink(missing_ok=True)
        cover_pdf_path.unlink(missing_ok=True)

    # The standalone HTML keeps the first member's view for reference.
    HTML_PATH.write_text(build_body(page_map, first), encoding="utf-8")
    print(f"wrote {HTML_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
