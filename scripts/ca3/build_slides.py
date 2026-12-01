#!/usr/bin/env python3
"""Render the CA3 slide deck as a template-faithful PDF.

The PPTX in this folder is the editable deliverable; this PDF mirrors it using
the same white background, Times New Roman type and LPU logo on every slide.
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slides_content as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "ca3"
HTML_PATH = OUT_DIR / "MandiSync_CA3_Slides.html"
PDF_PATH = OUT_DIR / "MandiSync_CA3_Slides.pdf"
CHROME = "/home/norissa/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"


def esc(text: str) -> str:
    return html.escape(str(text), quote=False)


def logo() -> str:
    return '<img class="logo" src="assets/template-logo.jpg" alt="Lovely Professional University">'


def page(number: int) -> str:
    return f'<span class="pageno">{number}</span>'


def title(text: str) -> str:
    value = text.upper()
    cls = "slide-title"
    if len(value) > 41:
        cls += " xlong"
    elif len(value) > 35:
        cls += " long"
    return f'<h2 class="{cls}">{esc(value)}</h2><div class="rule"></div>'


def bullets(items, cls: str = "") -> str:
    return '<ul class="bullets %s">%s</ul>' % (
        cls,
        "".join(f"<li>{esc(x)}</li>" for x in items),
    )


def table(headers, rows, widths) -> str:
    total = sum(widths)
    cols = "".join(f'<col style="width:{w / total * 100:.2f}%">' for w in widths)
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join(
        "<tr>" + "".join(f"<td>{esc(c)}</td>" for c in row) + "</tr>" for row in rows
    )
    return f'<table class="tbl"><colgroup>{cols}</colgroup><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def image(path: str, caption: str | None = None, cls: str = "") -> str:
    cap = f'<p class="caption">{esc(caption)}</p>' if caption else ""
    return f'<div class="img-wrap {cls}"><img src="{esc(path)}" alt="">{cap}</div>'


def build() -> str:
    slides = []
    for n, data in enumerate(S.SLIDES, start=1):
        kind = data["kind"]
        presenter = data.get("presenter")
        rgb = ""
        cls = "slide"
        style = ""
        if presenter:
            red, green, blue = S.PRESENTERS[presenter]["rgb"]
            rgb = f"{red},{green},{blue}"
            style = f' style="--c:{rgb}"'
            cls += " tint" if kind != "divider" else " divider"
        parts = [logo(), page(n)]

        if kind == "title":
            names = "".join(f'<p class="presenter">{esc(x)}</p>' for x in data["presented"])
            parts.append(f"""
<div class="titlebox">
  <p class="project">A PROJECT</p>
  <p class="on">on</p>
  <p class="project-title">&ldquo;{esc(data["title"])}&rdquo;</p>
</div>
<div class="presented">
  <p class="label">Presented By</p>
  {names}
</div>
<div class="supervision">
  <p class="label">Under the Supervision of</p>
  <p class="sup-name">{esc(data["supervisor"])}</p>
  <p class="session">{esc(data["session"])}</p>
</div>
<p class="url">{esc(S.M["live_url"])}</p>
<p class="url second">{esc(S.M["repo"])}</p>
""")
        elif kind == "outline":
            parts.append(title("OUTLINE"))
            parts.append('<ul class="outline-list">' + "".join(f"<li>{esc(x)}</li>" for x in data["items"]) + "</ul>")
        elif kind == "bullets":
            parts.append(title(data["title"]))
            parts.append(bullets(data["bullets"], "wide"))
        elif kind == "two_col":
            parts.append(title(data["title"]))
            parts.append(f"""
<div class="two">
  <div class="col">
    <h3>{esc(data["left_title"])}</h3>
    {bullets(data["left"], "col-list")}
  </div>
  <div class="col">
    <h3>{esc(data["right_title"])}</h3>
    {bullets(data["right"], "col-list")}
  </div>
</div>""")
        elif kind == "full_image":
            parts.append(title(data["title"]))
            parts.append(image(data["image"], data.get("caption"), "full"))
        elif kind == "image_right":
            parts.append(title(data["title"]))
            parts.append(f"""
<div class="split">
  {bullets(data["bullets"], "split-list")}
  {image(data["image"], data.get("caption"), "side")}
</div>""")
        elif kind == "table":
            parts.append(title(data["title"]))
            parts.append(table(data["headers"], data["rows"], data["widths"]))
        elif kind == "stats":
            parts.append(title(data["title"]))
            stats = "".join(
                f'<div class="stat"><b>{esc(v)}</b><span>{esc(l)}</span></div>' for v, l in data["stats"]
            )
            right = image(data["image"], None, "stats-side") if data.get("image") else ""
            parts.append(f"""
<div class="stats-layout">
  <div class="stats-left">
    {bullets(data["bullets"], "stats-list")}
    <div class="stat-row">{stats}</div>
    {f'<p class="note">{esc(data["note"])}</p>' if data.get("note") else ""}
  </div>
  {right}
</div>""")
        elif kind == "team":
            parts.append(title(data["title"]))
            parts.append(table(["Member", "Registration", "Main contribution"], data["rows"], [2.3, 1.5, 7.0]))
            parts.append(f'<p class="conclusion">{esc(data["conclusion"])}</p>')
            parts.append(f'<p class="url center">{esc(S.M["live_url"])} &nbsp;·&nbsp; {esc(S.M["repo"])}</p>')
        elif kind == "divider":
            parts.append(f"""
<div class="divider-body">
  <p class="welcome">WELCOME TO</p>
  <p class="role">{esc(data["role"])}</p>
  <p class="presented-by">Presented by</p>
  <p class="presenter-name">{esc(presenter)}</p>
</div>""")
        elif kind == "closing":
            parts.append(f"""
<div class="closing">
  <p class="thank">{esc(data["title"])}</p>
  <p class="questions">{esc(data["subtitle"])}</p>
  <p class="close-url">{esc(data["urls"][0])}</p>
  <p class="close-url">{esc(data["urls"][1])}</p>
</div>""")

        slides.append(f'<section class="{cls}"{style}>{"".join(parts)}</section>')

    css = """
@page { size: 13.333in 7.5in; margin: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: "Times New Roman", "Liberation Serif", serif; color: #111; background: #fff; }
.slide { width: 13.333in; height: 7.5in; padding: 0.72in 0.72in 0.55in; position: relative; background: #fff; page-break-after: always; break-after: page; overflow: hidden; }
.slide:last-child { page-break-after: auto; }
.slide.tint { background: radial-gradient(circle at 100% 100%, rgba(var(--c), .16) 0%, rgba(var(--c), .05) 36%, rgba(255,255,255,0) 68%), #fff; }
.slide.divider { background: radial-gradient(circle at 100% 100%, rgba(var(--c), .62) 0%, rgba(var(--c), .20) 40%, rgba(255,255,255,0) 74%), #fff; }
.slide.divider:before { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 0.16in; background: rgb(var(--c)); }
.divider-body { position: absolute; left: 0.95in; top: 1.85in; width: 9.6in; }
.welcome { margin: 0 0 0.12in; font-size: 16pt; font-weight: 700; letter-spacing: .24em; color: rgb(var(--c)); }
.role { margin: 0 0 0.55in; font-size: 43pt; font-weight: 700; line-height: 1.05; color: rgb(var(--c)); max-width: 9.4in; }
.presented-by { margin: 0 0 0.06in; font-size: 14pt; color: #555; }
.presenter-name { margin: 0; font-size: 25pt; font-weight: 700; color: #111; }
.logo { position: absolute; top: 0.06in; right: 0.16in; width: 2.68in; height: 1.33in; object-fit: fill; }
.pageno { position: absolute; right: 0.45in; bottom: 0.28in; font-size: 10pt; color: #555; }
.slide-title { margin: 0; font-size: 25pt; font-weight: 700; letter-spacing: .01em; color: #111; width: 9.4in; }
.slide-title.long { font-size: 22pt; }
.slide-title.xlong { font-size: 19.5pt; }
.rule { height: 1px; background: #bfbfbf; margin: 0.10in 0 0.26in; width: 12.0in; }
.bullets { margin: 0; padding-left: 0.28in; }
.bullets li { font-size: 17pt; line-height: 1.32; margin-bottom: 0.12in; }
.bullets.wide { width: 12.0in; }
.bullets.col-list li { font-size: 14pt; line-height: 1.28; margin-bottom: 0.075in; }
.bullets.split-list { width: 5.55in; }
.bullets.split-list li { font-size: 15.5pt; line-height: 1.3; margin-bottom: 0.11in; }
.bullets.stats-list { width: 5.7in; }
.bullets.stats-list li { font-size: 14pt; line-height: 1.28; margin-bottom: 0.07in; }
.two { display: flex; gap: 0.55in; }
.col { flex: 1; }
.col h3 { margin: 0 0 0.10in; font-size: 16pt; color: #1f4d38; }
.outline-list { margin: 0.05in 0 0; padding-left: 0.30in; columns: 1; }
.outline-list li { font-size: 16pt; line-height: 1.45; margin-bottom: 0.02in; }
.titlebox { position: absolute; top: 1.20in; left: 1.09in; width: 11.0in; text-align: center; }
.project { font-size: 30pt; margin: 0; }
.on { font-size: 30pt; margin: 0.02in 0; }
.project-title { font-size: 23pt; font-weight: 700; margin: 0.04in 0 0; line-height: 1.25; }
.presented { position: absolute; left: 0.55in; top: 4.90in; width: 5.6in; }
.supervision { position: absolute; left: 8.15in; top: 4.90in; width: 4.4in; }
.label { font-size: 12pt; font-weight: 700; margin: 0 0 0.06in; }
.presenter { font-size: 10.5pt; margin: 0 0 0.02in; }
.sup-name { font-size: 12pt; font-weight: 700; margin: 0 0 0.06in; }
.session { font-size: 10.5pt; margin: 0; }
.url { position: absolute; left: 0.55in; bottom: 0.58in; font-size: 8.5pt; color: #555; margin: 0; }
.url.second { bottom: 0.36in; }
.url.center { position: static; text-align: center; margin-top: 0.28in; }
.img-wrap { background: #fff; border: 1px solid #d5d5d5; padding: 0.06in; display: flex; align-items: center; justify-content: center; flex-direction: column; }
.img-wrap img { max-width: 100%; max-height: 100%; display: block; }
.img-wrap.full { height: 4.72in; width: 11.9in; }
.img-wrap.side { width: 6.35in; height: 4.72in; }
.img-wrap.stats-side { flex: 1; height: 4.6in; }
.split { display: flex; gap: 0.35in; align-items: flex-start; }
.split .img-wrap.side { margin-top: 0.02in; }
.caption { font-size: 10pt; font-style: italic; color: #555; margin: 0.06in 0 0; text-align: center; }
.tbl { width: 100%; border-collapse: collapse; font-size: 12.5pt; margin-top: 0.05in; }
.tbl th { background: #edf3ee; color: #1f4d38; text-align: left; padding: 0.08in 0.09in; border: 1px solid #cfddd2; font-size: 11.5pt; }
.tbl td { padding: 0.075in 0.09in; border: 1px solid #d8d8d8; vertical-align: top; line-height: 1.25; }
.stats-layout { display: flex; gap: 0.35in; align-items: flex-start; }
.stats-left { width: 5.6in; flex: none; }
.stat-row { display: flex; gap: 0.10in; margin-top: 0.18in; }
.stat { background: #edf3ee; border: 1px solid #cfddd2; padding: 0.08in 0.06in; text-align: center; flex: 1; }
.stat b { display: block; font-size: 16pt; color: #1f4d38; }
.stat span { font-size: 8.5pt; color: #555; }
.note { margin-top: 0.14in; font-size: 11pt; font-style: italic; color: #555; }
.conclusion { margin-top: 0.22in; text-align: center; font-style: italic; font-size: 14pt; color: #1f4d38; }
.closing { text-align: center; padding-top: 1.55in; }
.thank { font-size: 44pt; font-weight: 700; margin: 0 0 0.18in; }
.questions { font-size: 18pt; color: #555; margin: 0 0 0.55in; }
.close-url { font-size: 12pt; color: #333; margin: 0.08in 0; }
"""

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>MandiSync — CA3 Presentation</title>
<style>{css}</style></head><body>{''.join(slides)}</body></html>"""


def render_pdf() -> None:
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
        page = browser.new_page()
        page.goto(HTML_PATH.as_uri(), wait_until="load", timeout=180_000)
        page.wait_for_timeout(900)
        page.pdf(
            path=str(PDF_PATH),
            width="13.333in",
            height="7.5in",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        page.close()
        browser.close()
    print(f"wrote {PDF_PATH}")


def main() -> int:
    HTML_PATH.write_text(build(), encoding="utf-8")
    print(f"wrote {HTML_PATH}")
    render_pdf()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
