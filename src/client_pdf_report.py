"""Client-specific executive PDF report generation.

Builds a privacy-safe, print-ready report exclusively from the active dashboard
aggregate tables. It never reads the demo research register or customer-level data.
"""
from __future__ import annotations

from datetime import datetime
from io import BytesIO
import html
import re

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, KeepTogether,
)
from reportlab.graphics.shapes import Drawing, String
from reportlab.graphics.charts.barcharts import HorizontalBarChart


NAVY = colors.HexColor("#101426")
PINK = colors.HexColor("#C02670")
PALE = colors.HexColor("#FCE7F3")
INK = colors.HexColor("#202638")
MUTED = colors.HexColor("#647084")
GRID = colors.HexColor("#D8DCE5")


def _plain(value) -> str:
    """Convert scalar report values to safe printable text."""
    try:
        missing = pd.isna(value)
        if not hasattr(missing, "__len__") and bool(missing):
            return "—"
    except (TypeError, ValueError):
        pass
    text = str(value)
    return text.replace("—", "-").replace("–", "-").replace("×", "x").replace("’", "'")


def _validate_aggregate_report_tables(report_tables):
    """Reject direct customer identifiers before any content enters the PDF."""
    forbidden = {
        "customerid", "customer_id", "customer id", "surname", "firstname",
        "first_name", "lastname", "last_name", "customername", "customer_name",
        "email", "phone", "phonenumber", "accountnumber", "account_number",
        "address",
    }
    for table_name, frame in report_tables.items():
        if not isinstance(frame, pd.DataFrame):
            continue
        unsafe = [
            str(column).strip().lower().replace("-", "_")
            for column in frame.columns
        ]
        matched = [column for column in unsafe if column in forbidden]
        if matched:
            raise ValueError(
                f"PDF report table '{table_name}' contains direct customer identifier columns; "
                "only aggregate tables can be exported."
            )


def _p(value, style):
    return Paragraph(html.escape(_plain(value)), style)


def _format_metric(value, unit=""):
    try:
        number = float(value)
        if unit.lower() in {"percent", "%"}:
            return f"{number:,.2f}%"
        if unit.lower() in {"customers", "customer"}:
            return f"{number:,.0f}"
        return f"{number:,.2f}" if not number.is_integer() else f"{number:,.0f}"
    except (TypeError, ValueError):
        return _plain(value)


def _metric_lookup(tables):
    frame = tables.get("Filtered KPIs")
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return []
    rows = []
    for _, row in frame.iterrows():
        metric = _plain(row.get("Metric", ""))
        value = row.get("Value", "")
        unit = row.get("Unit", "")
        rows.append((metric, _format_metric(value, unit), _plain(unit)))
    return rows


def _churn_chart(tables, body_style):
    """Return a chart for the first available categorical churn summary."""
    for name in ("Country Summary", "Engagement Summary", "Product Summary",
                 "Age Summary", "Gender Summary", "Value Summary", "Risk Summary"):
        frame = tables.get(name)
        if not isinstance(frame, pd.DataFrame) or frame.empty:
            continue
        churn_col = next((c for c in frame.columns if str(c).lower() in {"churnrate", "churn rate"}), None)
        if churn_col is None:
            continue
        label_col = next((c for c in frame.columns if c != churn_col and str(c).lower() not in {"exited", "retained", "retentionrate"}), frame.columns[0])
        labels, values = [], []
        for _, row in frame.head(8).iterrows():
            try:
                raw = str(row[churn_col]).replace("%", "").replace(",", "").strip()
                value = float(raw)
                if value == value:
                    labels.append(_plain(row[label_col])[:22])
                    values.append(value)
            except (TypeError, ValueError):
                continue
        if not values:
            continue
        drawing = Drawing(475, max(110, 26 * len(values) + 35))
        chart = HorizontalBarChart()
        chart.x = 130
        chart.y = 18
        chart.height = max(80, 24 * len(values))
        chart.width = 315
        chart.data = [values]
        chart.categoryAxis.categoryNames = labels
        chart.categoryAxis.labels.fontName = "Helvetica"
        chart.categoryAxis.labels.fontSize = 7
        chart.valueAxis.labels.fontName = "Helvetica"
        chart.valueAxis.labels.fontSize = 7
        chart.valueAxis.valueMin = 0
        chart.valueAxis.valueMax = max(10, max(values) * 1.15)
        chart.valueAxis.valueStep = max(5, round(chart.valueAxis.valueMax / 4 / 5) * 5)
        chart.bars[0].fillColor = PINK
        chart.bars[0].strokeColor = PINK
        drawing.add(chart)
        return [Paragraph(f"Churn comparison - {html.escape(name)}", body_style), drawing]
    return []


def build_client_executive_pdf(
    report_tables: dict[str, pd.DataFrame],
    reporting_period: str,
    client_name: str = "Client",
    generated_at: datetime | None = None,
) -> bytes:
    """Create an executive PDF from aggregate tables for the active client view."""
    if not isinstance(report_tables, dict) or not report_tables:
        raise ValueError("No dashboard report tables are available. Upload data and open the Portfolio view first.")
    _validate_aggregate_report_tables(report_tables)
    safe_client = re.sub(r"[^A-Za-z0-9 &()._-]", "", str(client_name)).strip()[:80] or "Client"
    period = str(reporting_period or "Not specified")
    generated = generated_at or datetime.now()

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="EBTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=25, leading=30, textColor=NAVY, alignment=TA_LEFT, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="EBSubtitle", parent=styles["Heading2"], fontName="Helvetica",
        fontSize=13, leading=17, textColor=PINK, spaceAfter=8,
    ))
    styles.add(ParagraphStyle(
        name="EBSection", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=14, leading=18, textColor=NAVY, spaceBefore=9, spaceAfter=7,
    ))
    styles.add(ParagraphStyle(
        name="EBBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8.5, leading=12, textColor=INK, spaceAfter=5,
    ))
    styles.add(ParagraphStyle(
        name="EBCell", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=7, leading=9, textColor=INK, wordWrap="CJK",
    ))
    styles.add(ParagraphStyle(
        name="EBSmall", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=7, leading=9, textColor=MUTED,
    ))
    styles.add(ParagraphStyle(
        name="EBKPI", parent=styles["BodyText"], fontName="Helvetica-Bold",
        fontSize=10, leading=13, textColor=NAVY, alignment=TA_CENTER,
    ))

    buffer = BytesIO()
    page_size = landscape(A4)
    left = right = 15 * mm
    top = 17 * mm
    bottom = 15 * mm

    def page_chrome(canvas, doc):
        canvas.saveState()
        width, height = page_size
        canvas.setFillColor(NAVY)
        canvas.rect(0, height - 8 * mm, width, 8 * mm, fill=1, stroke=0)
        canvas.setFillColor(PINK)
        canvas.rect(0, height - 8 * mm, 5 * mm, 8 * mm, fill=1, stroke=0)
        canvas.setFont("Helvetica-Bold", 7)
        canvas.setFillColor(colors.white)
        canvas.drawString(left, height - 5.3 * mm, "EUROPEAN BANK  |  CLIENT INTELLIGENCE")
        canvas.setStrokeColor(GRID)
        canvas.line(left, 10 * mm, width - right, 10 * mm)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(left, 6 * mm, f"{safe_client}  |  {period}")
        canvas.drawRightString(width - right, 6 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(
        buffer, pagesize=page_size, rightMargin=right, leftMargin=left,
        topMargin=top, bottomMargin=bottom, title="Client Customer Intelligence & Retention Report",
        author="European Bank Intelligence Division",
    )
    frame = Frame(left, bottom, page_size[0] - left - right,
                  page_size[1] - top - bottom, id="normal")
    doc.addPageTemplates([PageTemplate(id="client-report", frames=frame, onPage=page_chrome)])

    story = [
        Spacer(1, 22 * mm),
        _p("EUROPEAN BANK", styles["EBTitle"]),
        _p("PRIVATE BANKING  |  INTELLIGENCE DIVISION", styles["EBSubtitle"]),
        Spacer(1, 9 * mm),
        _p("CUSTOMER INTELLIGENCE &amp; RETENTION REPORT", styles["EBSection"]),
        _p(f"Prepared for: {safe_client}", styles["EBBody"]),
        _p(f"Reporting period: {period}", styles["EBBody"]),
        _p(f"Generated: {generated.strftime('%d %B %Y, %H:%M')}", styles["EBBody"]),
        Spacer(1, 12 * mm),
        _p("CONFIDENTIAL CLIENT REPORT", styles["EBSubtitle"]),
        _p("This report summarises the aggregate portfolio view currently active in the dashboard. It contains no customer-level identifiers.", styles["EBBody"]),
        PageBreak(),
        _p("01  |  Executive Summary", styles["EBSection"]),
        _p("The following scorecard reflects the filtered portfolio view available when this report was generated.", styles["EBBody"]),
    ]

    metrics = _metric_lookup(report_tables)
    if metrics:
        # Compact scorecard, four metrics per row.
        for start in range(0, len(metrics), 4):
            chunk = metrics[start:start + 4]
            data = [[_p(m[0], styles["EBSmall"]) for m in chunk],
                    [_p(m[1], styles["EBKPI"]) for m in chunk]]
            while len(data[0]) < 4:
                data[0].append("")
                data[1].append("")
            tbl = Table(data, colWidths=[(page_size[0] - left - right) / 4] * 4, rowHeights=[18, 28])
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.5, GRID),
                ("INNERGRID", (0, 0), (-1, -1), 0.35, GRID),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 5),
                ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ]))
            story.extend([tbl, Spacer(1, 4 * mm)])
    else:
        story.append(_p("No filtered KPI table was present. The available aggregate tables are included below.", styles["EBBody"]))

    story.extend(_churn_chart(report_tables, styles["EBBody"]))
    story.extend([
        Spacer(1, 4 * mm),
        _p("02  |  Portfolio & Customer Analysis", styles["EBSection"]),
        _p("The following tables are drawn from the active dashboard report pack. Tables are capped at 100 rows in this PDF; the dashboard remains the source for interactive exploration.", styles["EBSmall"]),
    ])

    section_order = [
        "Country Summary", "Engagement Summary", "Product Summary", "Age Summary",
        "Gender Summary", "Value Summary", "Risk Summary",
    ]
    for table_name in section_order:
        frame_data = report_tables.get(table_name)
        if not isinstance(frame_data, pd.DataFrame):
            continue
        story.append(KeepTogether([_p(table_name, styles["EBSection"])]))
        if frame_data.empty:
            story.append(_p("No records available for this summary.", styles["EBBody"]))
            continue
        headers = [_p(col, styles["EBCell"]) for col in frame_data.columns]
        rows = [headers]
        for row in frame_data.head(100).itertuples(index=False, name=None):
            rows.append([_p(value, styles["EBCell"]) for value in row])
        col_width = (page_size[0] - left - right) / max(1, len(frame_data.columns))
        table = Table(rows, colWidths=[col_width] * len(frame_data.columns), repeatRows=1, hAlign="LEFT")
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.35, GRID),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [PALE, colors.white]),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.extend([table, Spacer(1, 4 * mm)])

    story.extend([
        PageBreak(),
        _p("03  |  Retention Interpretation & Action Priorities", styles["EBSection"]),
        _p("Use the risk, engagement and cohort summaries above to prioritise further investigation. These aggregate associations describe the supplied snapshot and do not establish causation or prove that an intervention will prevent churn.", styles["EBBody"]),
        _p("Recommended operating sequence", styles["EBSubtitle"]),
        _p("1. Review cohorts with elevated observed churn in the Risk, Engagement and demographic summaries.", styles["EBBody"]),
        _p("2. Validate individual customer circumstances and contact permissions in the bank's authorised systems before outreach.", styles["EBBody"]),
        _p("3. Design a measurable retention intervention, define a comparison group where appropriate, and monitor outcomes over subsequent reporting periods.", styles["EBBody"]),
        _p("04  |  Methodology, Data Quality & Limitations", styles["EBSection"]),
        _p("Reporting scope: current filtered dashboard view. The reporting period is taken from the uploaded dataset metadata held by the dashboard.", styles["EBBody"]),
        _p("Product ownership: NumOfProducts and HasCrCard describe recorded product count/card ownership; they do not measure transactions, spending, logins or actual product utilisation.", styles["EBBody"]),
        _p("Financial Value Score: an exploratory sample-relative proxy based on available attributes; it is not revenue, profitability, assets under management or customer lifetime value.", styles["EBBody"]),
        _p("Risk and churn: Exited is a recorded historical outcome in the supplied data, not a forward-looking probability unless a separately validated predictive model is explicitly used.", styles["EBBody"]),
        _p("Statistical interpretation: subgroup differences and confidence intervals are observational. Statistical significance does not imply business causality.", styles["EBBody"]),
        _p("Privacy: this PDF is generated from aggregate report tables only. It excludes customer IDs, names and row-level records.", styles["EBBody"]),
        _p("Source: client-provided dataset uploaded to the European Bank dashboard. Review the original file and dashboard validation messages for data-quality context.", styles["EBSmall"]),
    ])

    doc.build(story)
    return buffer.getvalue()
