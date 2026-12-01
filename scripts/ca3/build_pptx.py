#!/usr/bin/env python3
"""Build the CA3 PowerPoint from the supplied university template.

The template's title and outline slides are reused (including the LPU logo).
Every added slide keeps the same white background, Times New Roman type and
the logo in the top-right corner.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import slides_content as S  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "ca3"
TEMPLATE = OUT_DIR / "PPT_TEMPLATE.pptx"
LOGO = OUT_DIR / "assets" / "template-logo.jpg"
OUT = OUT_DIR / "MandiSync_CA3_Slides.pptx"

SLIDE_ASSETS = OUT_DIR / "assets" / "slides"

FONT = "Times New Roman"
BLACK = RGBColor(0x11, 0x11, 0x11)
GREY = RGBColor(0x55, 0x55, 0x55)
GREEN = RGBColor(0x1F, 0x4D, 0x38)
LIGHT = RGBColor(0xED, 0xF3, 0xEE)


def gradient_image(color: tuple[int, int, int], alpha: float, name: str) -> Path:
    """Bottom-right radial fade used as a soft slide background."""
    width, height = 1600, 900
    xx, yy = np.meshgrid(np.linspace(0, 1, width), np.linspace(0, 1, height))
    distance = np.sqrt(((1 - xx) ** 2 + (1 - yy) ** 2) / 2)
    strength = np.clip(1 - distance / 0.95, 0, 1) ** 2 * alpha
    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[..., 0] = color[0]
    rgba[..., 1] = color[1]
    rgba[..., 2] = color[2]
    rgba[..., 3] = (strength * 255).astype(np.uint8)
    path = SLIDE_ASSETS / name
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(path)
    return path


def add_background(slide, prs, path: Path) -> None:
    pic = slide.shapes.add_picture(str(path), 0, 0, prs.slide_width, prs.slide_height)
    tree = slide.shapes._spTree
    tree.remove(pic._element)
    tree.insert(2, pic._element)


def add_logo(slide) -> None:
    slide.shapes.add_picture(str(LOGO), Inches(10.49), Inches(0.06), Inches(2.68), Inches(1.33))


def add_page(slide, number: int) -> None:
    box = slide.shapes.add_textbox(Inches(12.2), Inches(7.08), Inches(0.7), Inches(0.28))
    p = box.text_frame.paragraphs[0]
    p.text = str(number)
    p.alignment = PP_ALIGN.RIGHT
    p.font.name = FONT
    p.font.size = Pt(10)
    p.font.color.rgb = GREY


def style_run(run, size: float, bold: bool = False, color=BLACK, italic: bool = False) -> None:
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def add_title(slide, text: str, size: float | None = None) -> None:
    label = text.upper()
    if size is None:
        size = 20 if len(label) > 41 else 22 if len(label) > 35 else 24
    box = slide.shapes.add_textbox(Inches(0.72), Inches(0.40), Inches(9.2), Inches(0.75))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = label
    style_run(p.runs[0], size, bold=True)
    line = slide.shapes.add_connector(1, Inches(0.72), Inches(1.16), Inches(12.55), Inches(1.16))
    line.line.color.rgb = RGBColor(0xBF, 0xBF, 0xBF)
    line.line.width = Pt(0.75)


def add_bullets(slide, bullets, left=0.85, top=1.55, width=5.6, height=4.9, size=16, space=8):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for i, text in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {text}"
        p.space_after = Pt(space)
        p.line_spacing = 1.15
        for run in p.runs:
            style_run(run, size)
    return box


def add_paragraph(slide, text, left, top, width, height, size=14, bold=False, italic=False,
                  color=BLACK, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.text = text
    p.alignment = align
    style_run(p.runs[0], size, bold=bold, italic=italic, color=color)
    return box


def add_picture_fit(slide, path: Path, left: float, top: float, max_w: float, max_h: float):
    with Image.open(path) as im:
        ratio = im.height / im.width
    w = max_w
    h = w * ratio
    if h > max_h:
        h = max_h
        w = h / ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))


def add_table(slide, headers, rows, widths, top=1.55, height=None, font=12.5):
    cols = len(headers)
    left, width = 0.72, 11.9
    height = height or min(5.0, 0.45 + 0.52 * len(rows))
    shape = slide.shapes.add_table(len(rows) + 1, cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = shape.table
    total = sum(widths)
    for i, w in enumerate(widths):
        table.columns[i].width = Inches(width * w / total)
    for j, head in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = head
        cell.fill.solid()
        cell.fill.fore_color.rgb = LIGHT
        p = cell.text_frame.paragraphs[0]
        style_run(p.runs[0], font, bold=True, color=GREEN)
        cell.margin_left = Inches(0.08)
        cell.margin_right = Inches(0.06)
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            p = cell.text_frame.paragraphs[0]
            style_run(p.runs[0], font)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.04)
    return shape


def blank_slide(prs, number: int, presenter: str | None = None, strong: bool = False):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    if presenter:
        info = S.PRESENTERS[presenter]
        name = f"gradient-{info['key']}-{'strong' if strong else 'soft'}.png"
        path = SLIDE_ASSETS / name
        if not path.exists():
            gradient_image(info["rgb"], 0.78 if strong else 0.16, name)
        add_background(slide, prs, path)
    add_logo(slide)
    add_page(slide, number)
    return slide


def build() -> None:
    prs = Presentation(str(TEMPLATE))

    # --- Template slide 1: title -------------------------------------------------
    title_slide = prs.slides[0]
    shape = next(sh for sh in title_slide.shapes if sh.has_text_frame and "A PROJECT" in sh.text_frame.text)
    shape.top = Inches(1.08)
    shape.height = Inches(1.95)
    tf = shape.text_frame
    tf.paragraphs[0].text = "A PROJECT"
    tf.paragraphs[1].text = "on"
    tf.paragraphs[2].text = f"\u201c{S.M['title']}\u201d"
    for p in tf.paragraphs:
        for run in p.runs:
            run.font.name = FONT
            run.font.size = Pt(24 if p is tf.paragraphs[2] else 28)
            run.font.color.rgb = BLACK
    tf.paragraphs[2].runs[0].font.bold = True

    for sh in title_slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip() == "Presented By":
            sh.top = Inches(4.95)
        if sh.has_text_frame and sh.text_frame.text.strip() == "Under the Supervision of":
            sh.top = Inches(4.95)
    names = "\n".join(S.SLIDES[0]["presented"])
    add_paragraph(title_slide, names, 0.53, 5.34, 5.6, 1.1, size=10.5)
    add_paragraph(title_slide, S.M["supervisor"], 8.25, 5.34, 4.4, 0.35, size=12, bold=True)
    add_paragraph(title_slide, S.M["semester"], 8.25, 5.72, 4.4, 0.30, size=10)
    add_paragraph(title_slide, S.M["live_url"], 0.53, 6.78, 6.4, 0.28, size=8.5, color=GREY)
    add_paragraph(title_slide, S.M["repo"], 0.53, 7.04, 7.0, 0.28, size=8.5, color=GREY)

    # --- Template slide 2: outline ----------------------------------------------
    outline = prs.slides[1]
    body = next(sh for sh in outline.shapes if sh.has_text_frame and "Problem Statement" in sh.text_frame.text)
    tf = body.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, item in enumerate(S.SLIDES[1]["items"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.level = 0
        p.space_after = Pt(0.5)
        for run in p.runs:
            style_run(run, 14)

    # --- Content slides ----------------------------------------------------------
    for number, data in enumerate(S.SLIDES[2:], start=3):
        kind = data["kind"]
        presenter = data.get("presenter")
        if kind == "divider":
            info = S.PRESENTERS[presenter]
            slide = blank_slide(prs, number, presenter, strong=True)
            bar = slide.shapes.add_shape(1, 0, 0, Inches(0.16), prs.slide_height)
            bar.fill.solid()
            bar.fill.fore_color.rgb = RGBColor(*info["rgb"])
            bar.line.fill.background()
            add_paragraph(slide, "WELCOME TO", 0.95, 1.85, 9.6, 0.4, size=16, bold=True,
                          color=RGBColor(*info["rgb"]))
            add_paragraph(slide, info["role"], 0.95, 2.35, 9.4, 1.5, size=40, bold=True,
                          color=RGBColor(*info["rgb"]))
            add_paragraph(slide, "Presented by", 0.95, 4.35, 6.0, 0.35, size=14, color=GREY)
            add_paragraph(slide, presenter, 0.95, 4.70, 8.0, 0.55, size=25, bold=True)
            continue
        if kind == "closing":
            slide = blank_slide(prs, number)
            add_paragraph(slide, data["title"], 0.8, 2.1, 11.7, 0.9, size=42, bold=True,
                          align=PP_ALIGN.CENTER)
            add_paragraph(slide, data["subtitle"], 0.8, 3.1, 11.7, 0.5, size=18,
                          align=PP_ALIGN.CENTER, color=GREY)
            add_paragraph(slide, "Live application: " + data["urls"][0], 0.8, 4.6, 11.7, 0.35,
                          size=12, align=PP_ALIGN.CENTER)
            add_paragraph(slide, "Repository: " + data["urls"][1], 0.8, 5.0, 11.7, 0.35,
                          size=12, align=PP_ALIGN.CENTER)
            continue

        slide = blank_slide(prs, number, presenter)
        add_title(slide, data["title"])

        if kind == "bullets":
            add_bullets(slide, data["bullets"], top=1.55, width=11.5, height=5.0, size=17, space=12)
        elif kind == "two_col":
            add_paragraph(slide, data["left_title"], 0.85, 1.48, 5.2, 0.35, size=15, bold=True, color=GREEN)
            add_bullets(slide, data["left"], left=0.85, top=1.95, width=5.2, height=4.5, size=14, space=8)
            add_paragraph(slide, data["right_title"], 6.65, 1.48, 5.2, 0.35, size=15, bold=True, color=GREEN)
            add_bullets(slide, data["right"], left=6.65, top=1.95, width=5.2, height=4.5, size=14, space=8)
        elif kind == "full_image":
            add_picture_fit(slide, OUT_DIR / data["image"], 0.65, 1.35, 12.0, 4.85)
            add_paragraph(slide, data["caption"], 0.8, 6.38, 11.6, 0.4, size=10.5, italic=True,
                          color=GREY, align=PP_ALIGN.CENTER)
        elif kind == "image_right":
            add_bullets(slide, data["bullets"], left=0.8, top=1.55, width=5.15, height=4.4, size=15, space=10)
            add_picture_fit(slide, OUT_DIR / data["image"], 6.25, 1.40, 6.45, 4.85)
            add_paragraph(slide, data["caption"], 6.25, 6.35, 6.45, 0.35, size=10, italic=True,
                          color=GREY, align=PP_ALIGN.CENTER)
        elif kind == "table":
            add_table(slide, data["headers"], data["rows"], data["widths"], top=1.45,
                      height=min(4.95, 0.5 + 0.55 * len(data["rows"])), font=12)
        elif kind == "stats":
            add_bullets(slide, data["bullets"], left=0.8, top=1.55, width=5.25, height=3.0, size=14.5, space=8)
            y = 4.75
            n = len(data["stats"])
            w = 5.25 / n
            for i, (value, label) in enumerate(data["stats"]):
                x = 0.8 + i * w
                box = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(w - 0.08), Inches(0.95))
                box.fill.solid()
                box.fill.fore_color.rgb = LIGHT
                box.line.color.rgb = RGBColor(0xCF, 0xDD, 0xD2)
                tf = box.text_frame
                tf.word_wrap = True
                tf.margin_left = Inches(0.05)
                tf.margin_right = Inches(0.05)
                tf.margin_top = Inches(0.03)
                tf.margin_bottom = Inches(0.03)
                tf.vertical_anchor = 1
                p = tf.paragraphs[0]
                p.text = value
                p.alignment = PP_ALIGN.CENTER
                style_run(p.runs[0], 14 if len(data["stats"]) > 2 else 18, bold=True, color=GREEN)
                p2 = tf.add_paragraph()
                p2.text = label
                p2.alignment = PP_ALIGN.CENTER
                style_run(p2.runs[0], 9, color=GREY)
            if data.get("image"):
                add_picture_fit(slide, OUT_DIR / data["image"], 6.25, 1.40, 6.45, 4.85)
            if data.get("note"):
                add_paragraph(slide, data["note"], 0.8, 6.15, 11.6, 0.4, size=11, italic=True, color=GREY)
        elif kind == "team":
            rows = data["rows"]
            shape = add_table(slide, ["Member", "Registration", "Main contribution"], rows,
                              [2.3, 1.5, 7.0], top=1.45, height=0.45 + 0.55 * len(rows), font=12)
            add_paragraph(slide, data["conclusion"], 0.8, 5.55, 11.6, 0.6, size=14, italic=True, color=GREEN,
                          align=PP_ALIGN.CENTER)
            add_paragraph(slide, "Live application: " + S.M["live_url"], 0.8, 6.35, 11.6, 0.3, size=10,
                          color=GREY, align=PP_ALIGN.CENTER)
            add_paragraph(slide, "Repository: " + S.M["repo"], 0.8, 6.65, 11.6, 0.3, size=10,
                          color=GREY, align=PP_ALIGN.CENTER)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    prs.save(str(OUT))
    print(f"wrote {OUT} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build()
