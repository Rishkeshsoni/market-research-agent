"""
Programmatic PDF Report Generator.

Compiles the market research report into a formatted A4 PDF using ReportLab.
Features:
- Professional header banner with document metadata
- Styled sections with the report content
- Tabular grid rendering of Pandas summary statistics
- Automatic page numbering (Page X of Y) and footer notes
"""

import os
import re
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
)
from reportlab.platypus.doctemplate import PageTemplate, BaseDocTemplate, Frame
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


# ── Colour palette ──────────────────────────────────────────────
BRAND_DARK = colors.HexColor("#1a1a2e")
BRAND_PRIMARY = colors.HexColor("#16213e")
BRAND_ACCENT = colors.HexColor("#0f3460")
BRAND_HIGHLIGHT = colors.HexColor("#e94560")
TEXT_DARK = colors.HexColor("#2c3e50")
TEXT_LIGHT = colors.HexColor("#ecf0f1")
TABLE_HEADER_BG = colors.HexColor("#16213e")
TABLE_ALT_ROW = colors.HexColor("#f5f6fa")


def _build_styles() -> dict:
    """Create custom paragraph styles for the report."""
    base = getSampleStyleSheet()

    styles = {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=base["Title"],
            fontSize=26,
            textColor=TEXT_LIGHT,
            alignment=TA_CENTER,
            spaceAfter=6,
        ),
        "subtitle": ParagraphStyle(
            "ReportSubtitle",
            parent=base["Normal"],
            fontSize=12,
            textColor=TEXT_LIGHT,
            alignment=TA_CENTER,
            spaceAfter=4,
        ),
        "heading": ParagraphStyle(
            "SectionHeading",
            parent=base["Heading1"],
            fontSize=16,
            textColor=BRAND_PRIMARY,
            spaceBefore=18,
            spaceAfter=10,
            borderWidth=1,
            borderColor=BRAND_HIGHLIGHT,
            borderPadding=(0, 0, 4, 0),
        ),
        "body": ParagraphStyle(
            "BodyText",
            parent=base["Normal"],
            fontSize=10,
            textColor=TEXT_DARK,
            leading=15,
            spaceAfter=8,
        ),
        "footer": ParagraphStyle(
            "FooterStyle",
            parent=base["Normal"],
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
        ),
    }
    return styles


def _header_banner(title: str, query: str, styles: dict) -> list:
    """Build the header banner flowables."""
    banner_data = [[
        Paragraph(f"<b>{title}</b>", styles["title"]),
    ]]
    banner_table = Table(banner_data, colWidths=[6.5 * inch])
    banner_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_DARK),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 24),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
    ]))

    meta_data = [[
        Paragraph(
            f"<b>Query:</b> {query} &nbsp;&nbsp;|&nbsp;&nbsp; "
            f"<b>Generated:</b> {datetime.now().strftime('%B %d, %Y at %H:%M')}",
            styles["subtitle"],
        )
    ]]
    meta_table = Table(meta_data, colWidths=[6.5 * inch])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), BRAND_ACCENT),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
    ]))

    return [banner_table, meta_table, Spacer(1, 20)]


def _parse_markdown_table(text: str) -> list[list[str]]:
    """Extract the first Markdown table from text into a list of rows."""
    lines = text.strip().splitlines()
    table_rows = []
    in_table = False

    for line in lines:
        stripped = line.strip()
        if "|" in stripped:
            # Skip separator rows like |---|---|
            if re.match(r"^\|[\s\-:|]+\|$", stripped):
                in_table = True
                continue
            cells = [c.strip() for c in stripped.split("|")]
            # Remove empty first/last from leading/trailing pipes
            if cells and cells[0] == "":
                cells = cells[1:]
            if cells and cells[-1] == "":
                cells = cells[:-1]
            if cells:
                table_rows.append(cells)
                in_table = True
        elif in_table:
            break  # End of table

    return table_rows


def _build_data_table(table_data: list[list[str]], styles: dict) -> Table:
    """Build a styled ReportLab table from parsed data."""
    if not table_data:
        return Paragraph("<i>No tabular data available.</i>", styles["body"])

    # Wrap cells in Paragraphs for text wrapping
    cell_style = ParagraphStyle(
        "TableCell", parent=styles["body"], fontSize=8, leading=10, spaceAfter=0
    )
    header_style = ParagraphStyle(
        "TableHeader", parent=cell_style, textColor=TEXT_LIGHT, fontName="Helvetica-Bold"
    )

    formatted = []
    for i, row in enumerate(table_data):
        if i == 0:
            formatted.append([Paragraph(str(c), header_style) for c in row])
        else:
            formatted.append([Paragraph(str(c), cell_style) for c in row])

    n_cols = max(len(r) for r in formatted)
    col_width = 6.3 * inch / n_cols

    table = Table(formatted, colWidths=[col_width] * n_cols)

    style_commands = [
        ("BACKGROUND", (0, 0), (-1, 0), TABLE_HEADER_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), TEXT_LIGHT),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]

    # Alternate row shading
    for i in range(1, len(formatted)):
        if i % 2 == 0:
            style_commands.append(
                ("BACKGROUND", (0, i), (-1, i), TABLE_ALT_ROW)
            )

    table.setStyle(TableStyle(style_commands))
    return table


class _NumberedCanvas(pdfcanvas.Canvas):
    """Canvas subclass that renders 'Page X of Y' and footer notes on every page."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total_pages)
            super().showPage()
        super().save()

    def _draw_footer(self, total_pages: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.grey)
        self.drawCentredString(
            A4[0] / 2, 15 * mm, f"Page {self._pageNumber} of {total_pages}"
        )
        self.drawString(
            20 * mm, 15 * mm,
            "Multi-Agent Market Research Report | Confidential"
        )
        self.drawRightString(
            A4[0] - 20 * mm, 15 * mm,
            datetime.now().strftime("%Y-%m-%d"),
        )
        self.restoreState()


def compile_pdf(
    report_text: str,
    query: str,
    metrics_markdown: str = "",
    output_path: str = "output/market_report.pdf",
) -> str:
    """
    Compile the final market research report into a styled A4 PDF.

    Args:
        report_text: The full report text (Markdown-formatted).
        query: The original search query.
        metrics_markdown: Optional Markdown table of financial metrics.
        output_path: File path for the output PDF.

    Returns:
        The absolute path to the generated PDF file.
    """
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=25 * mm,
    )

    styles = _build_styles()
    story = []

    # ── Header banner ────────────────────────────────────────────
    story.extend(_header_banner("Market Research Report", query, styles))

    # ── Report body ──────────────────────────────────────────────
    for line in report_text.split("\n"):
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 6))
        elif stripped.startswith("# "):
            story.append(Paragraph(stripped[2:], styles["heading"]))
        elif stripped.startswith("## "):
            story.append(Paragraph(stripped[3:], styles["heading"]))
        elif stripped.startswith("### "):
            story.append(
                Paragraph(f"<b>{stripped[4:]}</b>", styles["body"])
            )
        elif stripped.startswith("- ") or stripped.startswith("* "):
            story.append(
                Paragraph(f"&bull; {stripped[2:]}", styles["body"])
            )
        else:
            # Escape basic HTML-sensitive chars for ReportLab
            safe = stripped.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            # Preserve bold markers
            safe = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", safe)
            story.append(Paragraph(safe, styles["body"]))

    # ── Metrics table ────────────────────────────────────────────
    if metrics_markdown:
        story.append(Spacer(1, 12))
        story.append(Paragraph("Financial Metrics Summary", styles["heading"]))

        table_data = _parse_markdown_table(metrics_markdown)
        if table_data:
            story.append(_build_data_table(table_data, styles))
        else:
            story.append(
                Paragraph(
                    "<i>Metrics data was provided but could not be parsed into a table.</i>",
                    styles["body"],
                )
            )

    # ── Build PDF ────────────────────────────────────────────────
    doc.build(story, canvasmaker=_NumberedCanvas)

    abs_path = os.path.abspath(output_path)
    print(f"✅ PDF report generated: {abs_path}")
    return abs_path
