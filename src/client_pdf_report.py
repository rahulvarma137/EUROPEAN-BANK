"""Client-specific, aggregate-only executive PDF report generation."""
from __future__ import annotations

from datetime import datetime
from io import BytesIO
import html
import re
import math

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
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import HorizontalBarChart


NAVY = colors.HexColor("#101426")
PINK = colors.HexColor("#C02670")
PALE = colors.HexColor("#FCE7F3")
INK = colors.HexColor("#202638")
MUTED = colors.HexColor("#647084")
GRID = colors.HexColor("#D8DCE5")
PAGE_WIDTH, PAGE_HEIGHT = landscape(A4)


def safe_filename_component(value, fallback="report", max_length=80):
    """Return a filesystem-safe, bounded ASCII filename component."""
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value or ""))
    cleaned = cleaned.strip("._-")[:max(1, int(max_length))].strip("._-")
    return cleaned or fallback


def unique_export_name(value, used_names, max_length=31, fallback="Summary"):
    """Create a safe, unique export stem for Excel sheets or archive entries."""
    base = re.sub(r"[^A-Za-z0-9]+", "_", str(value or "")).strip("_-")
    base = base[:max(1, int(max_length))].strip("_-") or fallback
    candidate = base
    suffix_number = 2
    while candidate.casefold() in {str(item).casefold() for item in used_names}:
        suffix = f"_{suffix_number}"
        candidate = f"{base[:max(1, max_length - len(suffix))]}{suffix}"
        suffix_number += 1
    used_names.add(candidate)
    return candidate


def build_aggregate_excel_export(report_tables, reporting_period):
    """Serialize validated aggregate report tables into an Excel workbook."""
    from io import BytesIO

    validate_aggregate_report_tables(report_tables)
    buffer = BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        pd.DataFrame([
            {"Field": "Reporting period", "Value": str(reporting_period or "Not specified")},
            {"Field": "Report scope", "Value": "Filtered client portfolio summary"},
            {"Field": "Privacy", "Value": "Aggregate-only; no customer identifiers"},
        ]).to_excel(writer, index=False, sheet_name="Report_metadata")
        used_sheet_names = {"Report_metadata"}
        for report_name, report_frame in report_tables.items():
            sheet_name = unique_export_name(report_name, used_sheet_names, max_length=31)
            report_frame.to_excel(writer, index=False, sheet_name=sheet_name)
    return buffer.getvalue()


def build_aggregate_csv_zip_export(report_tables):
    """Serialize validated aggregate report tables into uniquely named CSV files."""
    from io import BytesIO
    from zipfile import ZIP_DEFLATED, ZipFile

    validate_aggregate_report_tables(report_tables)
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        used_archive_names = set()
        for report_name, report_frame in report_tables.items():
            safe_name = unique_export_name(
                report_name, used_archive_names, max_length=80, fallback="summary"
            )
            archive.writestr(f"{safe_name}.csv", report_frame.to_csv(index=False))
    return buffer.getvalue()


def report_tables_fingerprint(report_tables, reporting_period, client_name="Client"):
    """Fingerprint every visible PDF input so stale downloads are not offered."""
    validate_aggregate_report_tables(report_tables)
    source = "|".join([
        f"period:{reporting_period}",
        f"client:{client_name}",
        *(
            str(name) + ":" + frame.to_json(orient="split", date_format="iso")
            for name, frame in report_tables.items()
        ),
    ])
    import hashlib
    return hashlib.sha256(source.encode("utf-8")).hexdigest()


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


def validate_aggregate_report_tables(report_tables):
    """Reject customer-level identifiers and sensitive identity fields in exports."""
    forbidden = {
        "customerid", "clientid", "surname", "firstname", "lastname",
        "customername", "clientname", "email", "phone", "phonenumber",
        "mobile", "accountnumber", "address", "dateofbirth", "dob",
        "passport", "nationalid", "taxid",
    }
    if not isinstance(report_tables, dict) or not report_tables:
        raise ValueError("Report tables must be a non-empty dictionary of aggregate DataFrames.")
    for table_name, frame in report_tables.items():
        if not isinstance(frame, pd.DataFrame):
            raise ValueError(
                f"Report table '{table_name}' is not a DataFrame; only validated aggregate tables can be exported."
            )
        # Collapse spaces, underscores, hyphens and punctuation so common header
        # variants (e.g. "Customer ID", "customer_id", "Customer-ID") all match.
        normalized = [
            re.sub(r"[^a-z0-9]", "", str(column).strip().lower())
            for column in frame.columns
        ]
        matched = [column for column, key in zip(frame.columns, normalized) if key in forbidden]
        if matched:
            raise ValueError(
                f"Report table '{table_name}' contains customer identifier or sensitive identity "
                f"columns ({', '.join(map(str, matched))}); only aggregate tables can be exported."
            )


def _p(value, style):
    return Paragraph(html.escape(_plain(value)), style)


def _fmt(value, unit=""):
    try:
        number = float(str(value).replace(",", "").replace("%", "").strip())
        if not math.isfinite(number):
            return "—"
        if str(unit).lower() in {"percent", "%"}:
            return f"{number:,.2f}%"
        if str(unit).lower() in {"customers", "customer"}:
            return f"{number:,.0f}"
        return f"{number:,.2f}" if not number.is_integer() else f"{number:,.0f}"
    except (TypeError, ValueError):
        return _plain(value)


def _metric_lookup(tables):
    frame = tables.get("Filtered KPIs")
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return []
    return [
        (_plain(row.get("Metric", "")), _fmt(row.get("Value", ""), row.get("Unit", "")),
         _plain(row.get("Unit", "")))
        for _, row in frame.iterrows()
    ]


def _normalise_col(frame, candidates):
    lookup = {str(col).strip().lower().replace("_", "").replace(" ", ""): col for col in frame.columns}
    for candidate in candidates:
        key = candidate.lower().replace("_", "").replace(" ", "")
        if key in lookup:
            return lookup[key]
    return None


def _wilson_interval(successes, total, z=1.959963984540054):
    """95% Wilson interval for a binomial proportion; returns percentage points."""
    try:
        total = float(total)
        successes = float(successes)
        z = float(z)
    except (TypeError, ValueError):
        return None
    if (not all(math.isfinite(value) for value in (total, successes, z))
            or total <= 0 or successes < 0 or successes > total
            or not total.is_integer() or not successes.is_integer() or z <= 0):
        return None
    total = int(total)
    successes = int(successes)
    p = successes / total
    denom = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denom
    margin = z * math.sqrt((p * (1 - p) + z * z / (4 * total)) / total) / denom
    return max(0.0, (centre - margin) * 100), min(1.0, (centre + margin) * 100)


def _cohort_rows(tables):
    """Collect only grouped cohort summaries with a usable churn-rate column."""
    output = []
    names = ("Country Summary", "Engagement Summary", "Product Summary", "Age Summary",
             "Gender Summary", "Value Summary", "Risk Summary")
    for name in names:
        frame = tables.get(name)
        if not isinstance(frame, pd.DataFrame) or frame.empty:
            continue
        churn = _normalise_col(frame, ("ChurnRate", "Churn Rate"))
        metric_columns = {
            "customers", "customercount", "count", "exited", "exitedcustomers",
            "churnedcustomers", "retained", "retentionrate", "churnrate",
            "avgcustomers", "totalcustomers",
        }
        label = next((c for c in frame.columns if
                      re.sub(r"[^a-z0-9]", "", str(c).strip().lower()) not in metric_columns), None)
        customers = _normalise_col(frame, ("Customers", "CustomerCount", "Count"))
        exited = _normalise_col(frame, ("Exited", "ExitedCustomers", "ChurnedCustomers"))
        if churn is None or label is None:
            continue
        for _, row in frame.iterrows():
            try:
                rate = float(str(row[churn]).replace("%", "").replace(",", "").strip())
                if not math.isfinite(rate) or not 0 <= rate <= 100:
                    continue
                n = None if customers is None else float(str(row[customers]).replace(",", ""))
                e = None if exited is None else float(str(row[exited]).replace(",", ""))
                if n is not None and (not math.isfinite(n) or n < 0 or not n.is_integer()):
                    n = None
                if e is not None and (not math.isfinite(e) or e < 0 or not e.is_integer()):
                    e = None
                if n is not None and e is not None and e > n:
                    e = None
                output.append({
                    "source": name, "segment": _plain(row[label]), "rate": rate,
                    "customers": n, "exited": e,
                })
            except (TypeError, ValueError):
                continue
    return output


def _table_block(frame, styles, max_rows=12):
    if not isinstance(frame, pd.DataFrame) or frame.empty:
        return [_p("No aggregate records were supplied for this section.", styles["EBBody"])]
    shown = frame.head(max_rows)
    headers = [_p(col, styles["EBCell"]) for col in shown.columns]
    rows = [headers]
    for values in shown.itertuples(index=False, name=None):
        rows.append([_p(value, styles["EBCell"]) for value in values])
    available = PAGE_WIDTH - 30 * mm
    weights = [max(1, min(2.4, len(str(c)) / 10)) for c in shown.columns]
    total = sum(weights)
    widths = [available * weight / total for weight in weights]
    table = Table(rows, colWidths=widths, repeatRows=1, hAlign="LEFT")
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
    result = [table]
    if len(frame) > max_rows:
        result.append(_p(f"Showing {max_rows} of {len(frame):,} aggregate rows. Use the dashboard export for the complete table.", styles["EBSmall"]))
    return result


def _churn_chart(tables, styles):
    cohorts = sorted(_cohort_rows(tables), key=lambda item: item["rate"], reverse=True)[:8]
    if not cohorts:
        return [_p("No compatible grouped churn-rate series was available for a chart.", styles["EBSmall"])]
    labels = [f'{x["source"][:12]}: {x["segment"][:18]}' for x in cohorts]
    values = [x["rate"] for x in cohorts]
    drawing = Drawing(500, max(120, 24 * len(values) + 35))
    chart = HorizontalBarChart()
    chart.x, chart.y = 175, 18
    chart.width, chart.height = 310, max(85, 24 * len(values))
    chart.data = [values]
    chart.categoryAxis.categoryNames = labels
    chart.categoryAxis.labels.fontName = "Helvetica"
    chart.categoryAxis.labels.fontSize = 7
    chart.valueAxis.labels.fontName = "Helvetica"
    chart.valueAxis.labels.fontSize = 7
    chart.valueAxis.valueMin = 0
    chart.valueAxis.valueMax = max(10, max(values) * 1.15)
    chart.bars[0].fillColor = PINK
    chart.bars[0].strokeColor = PINK
    drawing.add(chart)
    return [drawing]


def build_client_executive_pdf(
    report_tables: dict[str, pd.DataFrame],
    reporting_period: str,
    client_name: str = "Client",
    generated_at: datetime | None = None,
) -> bytes:
    """Create a ten-section landscape A4 report from active client aggregate tables only."""
    if not isinstance(report_tables, dict) or not report_tables:
        raise ValueError("No dashboard report tables are available. Upload data and open the Portfolio view first.")
    validate_aggregate_report_tables(report_tables)
    safe_client = re.sub(r"[^A-Za-z0-9 &()._-]", "", str(client_name)).strip()[:80] or "Client"
    period = str(reporting_period or "Not specified")
    generated = generated_at or datetime.now()
    metrics = _metric_lookup(report_tables)
    cohorts = _cohort_rows(report_tables)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="EBTitle", parent=styles["Title"], fontName="Helvetica-Bold",
        fontSize=25, leading=30, textColor=NAVY, alignment=TA_LEFT, spaceAfter=7))
    styles.add(ParagraphStyle(name="EBSubtitle", parent=styles["Heading2"], fontName="Helvetica",
        fontSize=13, leading=17, textColor=PINK, spaceAfter=8))
    styles.add(ParagraphStyle(name="EBSection", parent=styles["Heading2"], fontName="Helvetica-Bold",
        fontSize=14, leading=18, textColor=NAVY, spaceBefore=5, spaceAfter=7))
    styles.add(ParagraphStyle(name="EBBody", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=8.5, leading=12, textColor=INK, spaceAfter=5))
    styles.add(ParagraphStyle(name="EBCell", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=7, leading=9, textColor=INK, wordWrap="CJK"))
    styles.add(ParagraphStyle(name="EBSmall", parent=styles["BodyText"], fontName="Helvetica",
        fontSize=7, leading=9, textColor=MUTED))
    styles.add(ParagraphStyle(name="EBKPI", parent=styles["BodyText"], fontName="Helvetica-Bold",
        fontSize=10, leading=13, textColor=NAVY, alignment=TA_CENTER))

    buffer = BytesIO()
    left = right = 15 * mm
    top, bottom = 17 * mm, 15 * mm

    def chrome(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(NAVY)
        canvas.rect(0, PAGE_HEIGHT - 8 * mm, PAGE_WIDTH, 8 * mm, fill=1, stroke=0)
        canvas.setFillColor(PINK)
        canvas.rect(0, PAGE_HEIGHT - 8 * mm, 5 * mm, 8 * mm, fill=1, stroke=0)
        canvas.setFont("Helvetica-Bold", 7)
        canvas.setFillColor(colors.white)
        canvas.drawString(left, PAGE_HEIGHT - 5.3 * mm, "EUROPEAN BANK  |  CLIENT INTELLIGENCE")
        canvas.setStrokeColor(GRID)
        canvas.line(left, 10 * mm, PAGE_WIDTH - right, 10 * mm)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(MUTED)
        canvas.drawString(left, 6 * mm, f"{safe_client}  |  {period}")
        canvas.drawRightString(PAGE_WIDTH - right, 6 * mm, f"Page {doc.page}")
        canvas.restoreState()

    doc = BaseDocTemplate(buffer, pagesize=landscape(A4), rightMargin=right, leftMargin=left,
        topMargin=top, bottomMargin=bottom, title="Client Customer Intelligence & Retention Report",
        author="European Bank Intelligence Division")
    frame = Frame(left, bottom, PAGE_WIDTH - left - right, PAGE_HEIGHT - top - bottom, id="normal")
    doc.addPageTemplates([PageTemplate(id="client-report", frames=frame, onPage=chrome)])

    story = [
        Spacer(1, 20 * mm),
        _p("EUROPEAN BANK", styles["EBTitle"]),
        _p("PRIVATE BANKING  |  INTELLIGENCE DIVISION", styles["EBSubtitle"]),
        Spacer(1, 8 * mm),
        _p("CUSTOMER INTELLIGENCE & RETENTION REPORT", styles["EBSection"]),
        _p(f"Prepared for: {safe_client}", styles["EBBody"]),
        _p(f"Reporting period: {period}", styles["EBBody"]),
        _p(f"Generated: {generated.strftime('%d %B %Y, %H:%M')}", styles["EBBody"]),
        Spacer(1, 12 * mm),
        _p("CONFIDENTIAL CLIENT REPORT", styles["EBSubtitle"]),
        _p("A portfolio-level summary generated exclusively from the active client dataset and current dashboard filters. No customer-level identifiers or row-level records are included.", styles["EBBody"]),
        PageBreak(),
        _p("01  |  Executive Summary & KPI Scorecard", styles["EBSection"]),
        _p("The scorecard below reflects the filtered client portfolio view at the time of generation. Values are not supplemented with demonstration data.", styles["EBBody"]),
    ]
    if metrics:
        for start in range(0, min(len(metrics), 16), 4):
            chunk = metrics[start:start + 4]
            data = [[_p(x[0], styles["EBSmall"]) for x in chunk],
                    [_p(x[1], styles["EBKPI"]) for x in chunk]]
            while len(data[0]) < 4:
                data[0].append("")
                data[1].append("")
            tbl = Table(data, colWidths=[(PAGE_WIDTH - left - right) / 4] * 4, rowHeights=[18, 28])
            tbl.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), PALE),
                ("BOX", (0, 0), (-1, -1), 0.5, GRID), ("INNERGRID", (0, 0), (-1, -1), 0.35, GRID),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (-1, -1), "CENTER")]))
            story.extend([tbl, Spacer(1, 4 * mm)])
    else:
        story.append(_p("Filtered KPI table was not available in the current report pack.", styles["EBBody"]))
    story.extend([Spacer(1, 3 * mm), _p("Executive reading", styles["EBSubtitle"]),
        _p("Use the portfolio KPIs as the headline view, then interpret cohort differences alongside sample sizes, data quality and the limitations in this report. A KPI is descriptive unless a validated statistical or predictive method is stated.", styles["EBBody"]),
        PageBreak(),
        _p("02  |  Portfolio Performance", styles["EBSection"]),
        _p("Portfolio totals and rates are taken from the active filtered KPI table. The cohort chart highlights the highest observed churn-rate groups among the available grouped summaries.", styles["EBBody"])])
    story.extend(_churn_chart(report_tables, styles))
    story.extend(_table_block(report_tables.get("Filtered KPIs"), styles, 16))
    story.extend([PageBreak(), _p("03  |  Customer Segmentation", styles["EBSection"]),
        _p("Segmentation results are shown at aggregate cohort level. Segment labels and boundaries follow the dashboard's supplied analysis; they should not be interpreted as universal customer classifications.", styles["EBBody"])])
    story.extend(_table_block(report_tables.get("Value Summary"), styles, 8))
    story.extend(_table_block(report_tables.get("Age Summary"), styles, 18))
    story.extend([PageBreak(), _p("04  |  Engagement & Product Intelligence", styles["EBSection"]),
        _p("Engagement and product tables describe recorded membership or product-count attributes. Product ownership is not proof of transactions, active usage, spending or digital-channel engagement.", styles["EBBody"])])
    story.extend(_table_block(report_tables.get("Engagement Summary"), styles, 18))
    story.extend(_table_block(report_tables.get("Product Summary"), styles, 18))
    story.extend([PageBreak(), _p("05  |  Financial Profile & Value Analysis", styles["EBSection"]),
        _p("Financial attributes should be interpreted in the context of the fields supplied by the client. Balance is not equivalent to revenue or profitability, and an engineered value score is a relative proxy rather than customer lifetime value.", styles["EBBody"])])
    story.extend(_table_block(report_tables.get("Value Summary"), styles, 18))
    story.extend([_p("Financial interpretation guardrail", styles["EBSubtitle"]),
        _p("Do not infer income, profitability, assets under management or future value unless those measures are explicitly present and validated in the uploaded source data.", styles["EBBody"]),
        PageBreak(), _p("06  |  Churn & Risk Intelligence", styles["EBSection"]),
        _p("The following risk and demographic summaries show historical outcomes in the uploaded data. They are descriptive signals for review, not automatically a prediction of future churn.", styles["EBBody"])])
    story.extend(_table_block(report_tables.get("Risk Summary"), styles, 18))
    story.extend(_table_block(report_tables.get("Country Summary"), styles, 18))
    story.extend(_table_block(report_tables.get("Gender Summary"), styles, 18))
    story.extend([PageBreak(), _p("07  |  Statistical Evidence & Confidence Intervals", styles["EBSection"]),
        _p("Where grouped customer counts and exited counts are both present, a 95% Wilson score interval is calculated for the observed churn proportion. This interval quantifies binomial sampling uncertainty; it does not adjust for confounding, selection bias or data quality.", styles["EBBody"])])
    evidence = []
    for item in cohorts:
        n, e = item["customers"], item["exited"]
        if n is None or e is None or n <= 0 or e < 0 or e > n:
            continue
        ci = _wilson_interval(e, n)
        evidence.append([item["source"], item["segment"], f"{int(n):,}", f"{int(e):,}",
                         f'{item["rate"]:.2f}%', f"{ci[0]:.2f}%–{ci[1]:.2f}%"])
    if evidence:
        evidence_frame = pd.DataFrame(evidence, columns=["Summary", "Cohort", "Customers", "Exited", "Observed churn", "95% Wilson CI"])
        story.extend(_table_block(evidence_frame, styles, 12))
    else:
        story.append(_p("Not estimable from the current aggregate report pack: the grouped tables do not jointly expose both customer denominators and exited counts. No confidence interval or significance test has been fabricated. Provide compatible aggregate counts or run inference on the governed source dataset to enable this section.", styles["EBBody"]))
    story.extend([_p("Inference limitations", styles["EBSubtitle"]),
        _p("No hypothesis-test p-values are reported because the current report contract does not guarantee independent observation-level data, a prespecified comparison, or sufficient test inputs. Overlapping cohort confidence intervals are not a formal test of difference.", styles["EBBody"]),
        PageBreak(), _p("08  |  Retention Recommendations & Action Plan", styles["EBSection"]),
        _p("Priorities below are ranked from the highest observed churn rates in the available grouped summaries. They are investigation priorities, not causal claims or guaranteed interventions.", styles["EBBody"])])
    ranked = sorted(cohorts, key=lambda x: x["rate"], reverse=True)
    if ranked:
        rec_rows = []
        for item in ranked[:8]:
            sample = "sample size not available" if item["customers"] is None else f'{int(item["customers"]):,} customers'
            rec_rows.append({"Source": item["source"], "Priority cohort": item["segment"],
                             "Observed churn": f'{item["rate"]:.2f}%', "Population": sample,
                             "Suggested review": "Validate cohort definition, customer context and contact eligibility; test a measurable retention action."})
        story.extend(_table_block(pd.DataFrame(rec_rows), styles, 8))
    else:
        story.append(_p("No compatible cohort churn-rate summary was available. Start with data validation and produce grouped churn summaries before prioritising interventions.", styles["EBBody"]))
    story.extend([_p("Operating action plan", styles["EBSubtitle"]),
        _p("1. Validate the cohort's denominator, period coverage and business definition.", styles["EBBody"]),
        _p("2. Review customer circumstances and contact permissions only in authorised bank systems.", styles["EBBody"]),
        _p("3. Design a measurable intervention with a suitable comparison or holdout group where feasible.", styles["EBBody"]),
        _p("4. Monitor subsequent-period retention, complaints and customer outcomes; revise or stop actions that do not demonstrate benefit.", styles["EBBody"]),
        PageBreak(), _p("09  |  Data Quality, Methodology & Formulas", styles["EBSection"]),
        _p("This PDF is built from the dashboard's aggregate report tables, not the original row-level dataset. Therefore, it cannot independently certify source-file completeness, duplicate rates, schema validity or every transformation.", styles["EBBody"]),
        _p("Reporting controls", styles["EBSubtitle"]),
        _p("• Direct customer identifiers (including customer IDs, names, email, phone and account numbers) are rejected in report table columns.", styles["EBBody"]),
        _p("• Only DataFrame report tables supplied by the active dashboard session are rendered; no 2025 demonstration metrics are added to a client report.", styles["EBBody"]),
        _p("• Tables are capped in the PDF for readability. Dashboard Excel/CSV exports remain the detailed aggregate reference.", styles["EBBody"]),
        _p("• Missing, incompatible or insufficient aggregate fields are disclosed rather than replaced with invented values.", styles["EBBody"]),
        _p("Data-quality items to confirm against the uploaded source", styles["EBSubtitle"]),
        _p("Confirm reporting-period coverage, required-column presence, missingness, duplicate records, valid category values, numeric ranges and reconciliation of cohort totals to the portfolio total. Use the validation results from the active upload.", styles["EBBody"]),
        _p("Core formulas (where the corresponding fields are available)", styles["EBSubtitle"]),
        _p("Customer count = number of distinct valid customer records in the reporting population.", styles["EBBody"]),
        _p("Churn rate (%) = exited customers / eligible customers x 100.", styles["EBBody"]),
        _p("Retention rate (%) = retained customers / eligible customers x 100.", styles["EBBody"]),
        _p("Average balance = sum of valid balances / number of records with valid balance.", styles["EBBody"]),
        _p("Average products = sum of recorded product counts / eligible customer count.", styles["EBBody"]),
        _p("Relationship Strength Index (RSI) = 60 × IsActiveMember + 10 × NumOfProducts. This is a rule-based relationship proxy, not a churn probability.", styles["EBBody"]),
        _p("Engagement Score = 50 × IsActiveMember + 10 × min(NumOfProducts, 3) + 2 × Tenure. This is an engineered engagement proxy based on the supplied snapshot fields.", styles["EBBody"]),
        _p("Financial Value Score = 0.50 × percentile rank(Balance) + 0.30 × percentile rank(EstimatedSalary) + 0.20 × percentile rank(CreditScore). Ranks are calculated within the loaded cohort; the score is sample-relative.", styles["EBBody"]),
        _p("Value segment = quartile band of the Financial Value Score (Low, Moderate, High, Premium), subject to available distinct quantile bands in the data.", styles["EBBody"]),
        _p("High-balance flag = Balance greater than or equal to the loaded cohort's 75th percentile (Q75). The threshold is cohort-relative and is held constant while dashboard filters change.", styles["EBBody"]),
        _p("Risk flag = first matching rule in this order: Exited; inactive and high-balance; inactive; single-product; otherwise Monitor. Rule precedence matters when a record matches more than one condition.", styles["EBBody"]),
        _p("95% Wilson interval = score interval for a binomial proportion, using z = 1.96; reported only when both exited count and denominator are available.", styles["EBBody"]),
        _p("Formula availability note: engineered-feature formulas above describe the dashboard's standard preparation pipeline. They are applicable only when the required source fields are present and the corresponding features are calculated by that pipeline.", styles["EBBody"]),
        _p("Interpretation limitations", styles["EBSubtitle"]),
        _p("Product ownership does not establish utilisation. A financial value score is a relative proxy, not revenue, profit or customer lifetime value. Historical Exited outcomes are not forward-looking predictions. Observational associations do not establish causality. A statistical interval does not remove bias or measurement error.", styles["EBBody"]),
        _p(f"Source: client-provided dataset currently active in the dashboard. Reporting period: {period}. Generated: {generated.strftime('%d %B %Y, %H:%M')}.", styles["EBSmall"])])
    doc.build(story)
    return buffer.getvalue()
