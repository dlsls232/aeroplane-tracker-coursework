from pathlib import Path
import re

from docx import Document
from docx.shared import Cm, Pt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem,
    Table, TableStyle, Preformatted, PageBreak
)
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "COURSEWORK_REPORT.md"
PDF = ROOT / "docs" / "COURSEWORK_REPORT.pdf"
DOCX = ROOT / "docs" / "COURSEWORK_REPORT.docx"
text = SOURCE.read_text(encoding="utf-8")
lines = text.splitlines()

# DOCX generation
doc = Document()
section = doc.sections[0]
section.top_margin = Cm(2)
section.bottom_margin = Cm(2)
section.left_margin = Cm(2.5)
section.right_margin = Cm(1.8)
normal = doc.styles["Normal"]
normal.font.name = "Arial"
normal.font.size = Pt(10.5)
normal.paragraph_format.space_after = Pt(6)
for style_name in ("Heading 1", "Heading 2", "Heading 3"):
    doc.styles[style_name].font.name = "Arial"

in_code = False
code_lines = []
for raw in lines:
    s = raw.rstrip()
    if s.startswith("```"):
        if in_code:
            p = doc.add_paragraph()
            run = p.add_run("\n".join(code_lines))
            run.font.name = "Consolas"
            run.font.size = Pt(9)
            code_lines = []
            in_code = False
        else:
            in_code = True
        continue
    if in_code:
        code_lines.append(s)
        continue
    if not s:
        continue
    if s.startswith("# "):
        doc.add_heading(s[2:].strip(), 0)
    elif s.startswith("## "):
        doc.add_heading(s[3:].strip(), 1)
    elif s.startswith("### "):
        doc.add_heading(s[4:].strip(), 2)
    elif re.match(r"^\d+\.\s+", s):
        doc.add_paragraph(re.sub(r"^\d+\.\s+", "", s), style="List Number")
    elif s.startswith("- "):
        doc.add_paragraph(s[2:], style="List Bullet")
    elif s.startswith("**") and s.endswith("**"):
        p = doc.add_paragraph()
        p.add_run(s[2:-2]).bold = True
    else:
        p = doc.add_paragraph()
        # Preserve readable text while removing lightweight Markdown emphasis.
        clean = re.sub(r"\*\*(.*?)\*\*", r"\1", s)
        clean = re.sub(r"`([^`]+)`", r"\1", clean)
        p.add_run(clean)
DOCX.parent.mkdir(parents=True, exist_ok=True)
doc.save(DOCX)

# PDF generation
font_regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
font_bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
pdfmetrics.registerFont(TTFont("DejaVu", font_regular))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", font_bold))
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="ReportTitle", parent=styles["Title"], fontName="DejaVu-Bold", fontSize=17, leading=21, alignment=TA_CENTER, spaceAfter=18))
styles.add(ParagraphStyle(name="H1x", parent=styles["Heading1"], fontName="DejaVu-Bold", fontSize=15, leading=18, spaceBefore=13, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", parent=styles["Heading2"], fontName="DejaVu-Bold", fontSize=12, leading=15, spaceBefore=10, spaceAfter=6, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", parent=styles["BodyText"], fontName="DejaVu", fontSize=9.5, leading=13, alignment=TA_JUSTIFY, spaceAfter=6))
styles.add(ParagraphStyle(name="Codex", parent=styles["Code"], fontName="DejaVu", fontSize=8, leading=10))
story = []
paragraph = []
list_items = []
list_kind = None
code_mode = False
code_buf = []

def flush_paragraph():
    global paragraph
    if paragraph:
        value = " ".join(paragraph)
        value = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", value)
        value = re.sub(r"`([^`]+)`", r"<font name='Courier'>\1</font>", value)
        story.append(Paragraph(value, styles["Bodyx"]))
        paragraph = []

def flush_list():
    global list_items, list_kind
    if list_items:
        flow_items = [ListItem(Paragraph(re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", escape(x)), styles["Bodyx"])) for x in list_items]
        story.append(ListFlowable(flow_items, bulletType="1" if list_kind == "number" else "bullet", leftIndent=18))
        story.append(Spacer(1, 4))
        list_items = []
        list_kind = None

for raw in lines:
    s = raw.strip()
    if s.startswith("```"):
        flush_paragraph(); flush_list()
        if code_mode:
            story.append(Preformatted("\n".join(code_buf), styles["Codex"]))
            code_buf = []
            code_mode = False
        else:
            code_mode = True
        continue
    if code_mode:
        code_buf.append(raw)
        continue
    if not s:
        flush_paragraph(); flush_list()
        continue
    if s.startswith("# "):
        flush_paragraph(); flush_list()
        story.append(Paragraph(escape(s[2:]), styles["ReportTitle"]))
    elif s.startswith("## "):
        flush_paragraph(); flush_list()
        story.append(Paragraph(escape(s[3:]), styles["H1x"]))
    elif s.startswith("### "):
        flush_paragraph(); flush_list()
        story.append(Paragraph(escape(s[4:]), styles["H2x"]))
    elif re.match(r"^\d+\.\s+", s):
        flush_paragraph()
        if list_kind not in (None, "number"): flush_list()
        list_kind = "number"
        list_items.append(re.sub(r"^\d+\.\s+", "", s))
    elif s.startswith("- "):
        flush_paragraph()
        if list_kind not in (None, "bullet"): flush_list()
        list_kind = "bullet"
        list_items.append(s[2:])
    else:
        flush_list()
        paragraph.append(escape(s))
flush_paragraph(); flush_list()
if code_mode and code_buf:
    story.append(Preformatted("\n".join(code_buf), styles["Codex"]))
SimpleDocTemplate(str(PDF), pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=1.8*cm, bottomMargin=1.8*cm, title="Пояснительная записка к курсовой работе", author="Aeroplane Tracker Coursework").build(story)
print(f"Generated {PDF.name} ({PDF.stat().st_size} bytes) and {DOCX.name} ({DOCX.stat().st_size} bytes)")
