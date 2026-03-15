"""
Excel spreadsheet builder using openpyxl.
Creates a professional 5-sheet workbook:
  1. Company Profile       — full company snapshot and why they were chosen
  2. Candidate Analysis    — scoring matrix and ROI projection
  3. Content Calendar      — 30-post monthly calendar with color-coded categories
  4. Post Library          — full post details (caption, hashtags, image filename, etc.)
  5. Analytics & Targets   — KPIs, current vs. target metrics, revenue projections
"""

from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import (
    Alignment, Border, Font, GradientFill, PatternFill, Side
)
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.series import DataPoint


# ── Color palette ──────────────────────────────────────────────────────────────
NAVY    = "FF0B2D6B"
NAVY_D  = "FF061B42"
ORANGE  = "FFFF6B00"
ORANGE_L= "FFFFD0AA"
WHITE   = "FFFFFFFF"
OFF_W   = "FFF5F8FF"
L_BLUE  = "FFE8EEFF"
GOLD    = "FFFFDA44"
GREEN   = "FF28A745"
RED_L   = "FFFFDADA"
GREEN_L = "FFD4EDDA"

# Category → fill color mapping
CATEGORY_COLORS = {
    "Service Highlight":     ("FF0B2D6B", "FFFFFFFF"),  # navy bg, white text
    "Educational Tip":       ("FF1565C0", "FFFFFFFF"),
    "Customer Testimonial":  ("FF6A1B9A", "FFFFFFFF"),
    "Seasonal / Promotional":("FFFF6B00", "FFFFFFFF"),
    "Emergency Service":     ("FFC62828", "FFFFFFFF"),
    "Company Culture":       ("FF2E7D32", "FFFFFFFF"),
}

PLATFORM_COLORS = {
    "Instagram": "FFE91E8C",
    "Facebook":  "FF1877F2",
    "Both":      "FF7C4DFF",
}


def _hdr(bold=True, size=12, color="FFFFFFFF", bg=NAVY):
    """Return a Font + PatternFill combo dict."""
    return {"font": Font(bold=bold, size=size, color=color),
            "fill": PatternFill("solid", fgColor=bg)}


def _style(ws, cell_ref, font=None, fill=None, align=None, border=None):
    cell = ws[cell_ref]
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if align:
        cell.alignment = align
    if border:
        cell.border = border
    return cell


def _thin_border():
    s = Side(style="thin", color="FFB0BEC5")
    return Border(left=s, right=s, top=s, bottom=s)


def _header_row(ws, row: int, values: list, bg=NAVY, fg="FFFFFFFF", height=30):
    ws.row_dimensions[row].height = height
    for col, val in enumerate(values, 1):
        cell = ws.cell(row=row, column=col, value=val)
        cell.font = Font(bold=True, size=11, color=fg)
        cell.fill = PatternFill("solid", fgColor=bg)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = _thin_border()


def _row_fill(ws, row: int, ncols: int, bg: str):
    for col in range(1, ncols + 1):
        ws.cell(row=row, column=col).fill = PatternFill("solid", fgColor=bg)


def _autofit(ws, min_w=10, max_w=60):
    for col in ws.columns:
        best = min_w
        for cell in col:
            if cell.value:
                best = max(best, min(max_w, len(str(cell.value)) + 4))
        ws.column_dimensions[get_column_letter(col[0].column)].width = best


# ── Sheet 1: Company Profile ───────────────────────────────────────────────────

def _build_profile_sheet(ws, company: dict):
    ws.title = "Company Profile"
    ws.sheet_view.showGridLines = False

    # Banner
    ws.merge_cells("A1:G1")
    ws["A1"] = "🏠  LEGACY MECHANICAL  —  Social Media Automation Client Profile"
    ws["A1"].font = Font(bold=True, size=18, color=WHITE)
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 50

    ws.merge_cells("A2:G2")
    ws["A2"] = (
        f"Noblesville, Indiana  |  Hamilton County  |  "
        f"Chosen as Ideal $2,000/month Social Media Automation Client"
    )
    ws["A2"].font = Font(bold=False, size=12, color=NAVY)
    ws["A2"].fill = PatternFill("solid", fgColor=L_BLUE)
    ws["A2"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[2].height = 26

    # Section: Basic Info
    _header_row(ws, 4, ["Field", "Value"], bg=NAVY)
    info_rows = [
        ("Legal Name",         company["legal_name"]),
        ("Operating Name",     company["name"]),
        ("Address",            f"{company['address']}, {company['city']}, {company['state']} {company['zip']}"),
        ("County",             company["county"]),
        ("Phone",              company["phone"]),
        ("Website",            company["website_url"]),
        ("Owner",              company["owner_name"]),
        ("Years in Business",  f"{company['founded_years_ago']}+ years"),
        ("Dealer Status",      "American Standard Authorized Dealer"),
        ("Google Rating",      f"⭐ {company['google_rating']} / 5.0  ({company['review_count']} reviews)"),
        ("Business Type",      "Family-owned HVAC & Plumbing — Residential & Commercial"),
        ("Service Areas",      ", ".join(company["service_areas"])),
    ]
    for r, (field, value) in enumerate(info_rows, 5):
        ws.cell(row=r, column=1, value=field).font = Font(bold=True, size=11)
        ws.cell(row=r, column=1).fill = PatternFill("solid", fgColor=L_BLUE)
        ws.cell(row=r, column=2, value=value).font = Font(size=11)
        bg = OFF_W if r % 2 == 0 else WHITE
        ws.cell(row=r, column=2).fill = PatternFill("solid", fgColor=bg)
        for col in [1, 2]:
            ws.cell(row=r, column=col).border = _thin_border()
            ws.cell(row=r, column=col).alignment = Alignment(vertical="center", wrap_text=True)
        ws.row_dimensions[r].height = 22

    next_r = 5 + len(info_rows) + 1

    # Section: Current vs Target Social Media
    ws.merge_cells(f"A{next_r}:G{next_r}")
    ws[f"A{next_r}"] = "📊  SOCIAL MEDIA GAP  —  Current vs. 6-Month Target"
    ws[f"A{next_r}"].font = Font(bold=True, size=13, color=WHITE)
    ws[f"A{next_r}"].fill = PatternFill("solid", fgColor=ORANGE)
    ws[f"A{next_r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[next_r].height = 28
    next_r += 1

    _header_row(ws, next_r, ["Metric", "Current (NOW)", "Target (6 months)", "Growth"], bg=NAVY_D)
    next_r += 1

    social_rows = [
        ("Facebook Likes",       171,    1500,   None),
        ("Instagram Followers",  846,    3500,   None),
        ("Monthly Reach",        "~500", 25000,  None),
        ("Social-Driven Leads",  "~0",   8,      None),
        ("Monthly Bookings",     "~0",   5,      None),
    ]
    for r, (metric, current, target, _) in enumerate(social_rows, next_r):
        ws.cell(row=r, column=1, value=metric).font = Font(bold=True)
        ws.cell(row=r, column=2, value=current).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=3, value=target).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=3).font = Font(bold=True, color="FF0B2D6B")
        # Growth calc (where possible)
        if isinstance(current, int) and isinstance(target, int):
            pct = f"+{((target - current) / current * 100):.0f}%"
            ws.cell(row=r, column=4, value=pct).font = Font(bold=True, color="FF28A745")
            ws.cell(row=r, column=4).alignment = Alignment(horizontal="center")
        bg = L_BLUE if r % 2 == 0 else WHITE
        for col in range(1, 5):
            ws.cell(row=r, column=col).fill = PatternFill("solid", fgColor=bg)
            ws.cell(row=r, column=col).border = _thin_border()
        ws.row_dimensions[r].height = 22
    next_r += len(social_rows) + 1

    # Services list
    ws.merge_cells(f"A{next_r}:G{next_r}")
    ws[f"A{next_r}"] = "🔧  Services Offered"
    ws[f"A{next_r}"].font = Font(bold=True, size=13, color=WHITE)
    ws[f"A{next_r}"].fill = PatternFill("solid", fgColor=NAVY)
    ws[f"A{next_r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[next_r].height = 28
    next_r += 1

    for i, service in enumerate(company["services"]):
        ws.cell(row=next_r, column=1, value=f"  ✓  {service}")
        ws.cell(row=next_r, column=1).font = Font(size=11)
        ws.cell(row=next_r, column=1).fill = PatternFill(
            "solid", fgColor=L_BLUE if i % 2 == 0 else WHITE)
        ws.row_dimensions[next_r].height = 20
        next_r += 1

    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 16


# ── Sheet 2: Candidate Analysis ────────────────────────────────────────────────

def _build_analysis_sheet(ws, analysis: dict):
    ws.title = "Candidate Analysis"
    ws.sheet_view.showGridLines = False

    # Title
    ws.merge_cells("A1:H1")
    ws["A1"] = f"🎯  WHY LEGACY MECHANICAL?  —  Client Selection Score: {analysis['score']}/100"
    ws["A1"].font = Font(bold=True, size=16, color=WHITE)
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 48

    # Reasoning paragraph
    ws.merge_cells("A2:H5")
    ws["A2"] = analysis["reasoning"]
    ws["A2"].font = Font(size=11, color="FF0D1B2A")
    ws["A2"].fill = PatternFill("solid", fgColor=L_BLUE)
    ws["A2"].alignment = Alignment(wrap_text=True, vertical="top")
    ws.row_dimensions[2].height = 80

    # Scoring matrix
    ws.merge_cells("A7:H7")
    ws["A7"] = "📋  Selection Scoring Matrix"
    ws["A7"].font = Font(bold=True, size=13, color=WHITE)
    ws["A7"].fill = PatternFill("solid", fgColor=ORANGE)
    ws["A7"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[7].height = 28

    _header_row(ws, 8, ["Criterion", "Score", "Max", "Result", "Notes"], bg=NAVY_D)

    for r, item in enumerate(analysis["selection_criteria"], 9):
        pct = item["score"] / item["max"]
        result = "✅ Excellent" if pct == 1.0 else ("✅ Strong" if pct >= 0.8 else "⚠️ Good")
        ws.cell(row=r, column=1, value=item["criterion"]).font = Font(bold=True, size=11)
        ws.cell(row=r, column=2, value=item["score"]).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=3, value=item["max"]).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=4, value=result)
        ws.cell(row=r, column=5, value=item["notes"])
        bg = GREEN_L if pct >= 0.8 else L_BLUE
        for col in range(1, 6):
            ws.cell(row=r, column=col).fill = PatternFill("solid", fgColor=bg.replace("FF", ""))
            ws.cell(row=r, column=col).border = _thin_border()
        ws.row_dimensions[r].height = 22

    total_r = 9 + len(analysis["selection_criteria"])
    ws.cell(row=total_r, column=1, value="TOTAL SCORE").font = Font(bold=True, size=12, color=WHITE)
    ws.cell(row=total_r, column=1).fill = PatternFill("solid", fgColor=NAVY)
    ws.cell(row=total_r, column=2, value=analysis["score"]).font = Font(bold=True, size=12, color=WHITE)
    ws.cell(row=total_r, column=2).fill = PatternFill("solid", fgColor=NAVY)
    ws.cell(row=total_r, column=2).alignment = Alignment(horizontal="center")
    ws.row_dimensions[total_r].height = 28

    # ROI projection
    roi = analysis["roi_calculation"]
    roi_r = total_r + 2
    ws.merge_cells(f"A{roi_r}:H{roi_r}")
    ws[f"A{roi_r}"] = "💰  ROI Projection — $2,000/Month Investment"
    ws[f"A{roi_r}"].font = Font(bold=True, size=13, color=WHITE)
    ws[f"A{roi_r}"].fill = PatternFill("solid", fgColor=ORANGE)
    ws[f"A{roi_r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[roi_r].height = 28
    roi_r += 1

    _header_row(ws, roi_r, ["Metric", "Value", "Notes"], bg=NAVY_D)
    roi_r += 1

    roi_items = [
        ("Monthly Service Fee",        f"${roi['monthly_fee']:,}",      "Flat rate for full social automation"),
        ("Avg HVAC Job Value",          f"${roi['avg_hvac_job_value']:,}", "System replacement + install"),
        ("Avg Plumbing Job Value",      f"${roi['avg_plumbing_job_value']:,}", "Service call average"),
        ("Projected Leads (Month 1-3)", f"{roi['projected_leads_month_1_3']}/mo", "Conservative ramp-up"),
        ("Projected Leads (Month 4-6)", f"{roi['projected_leads_month_4_6']}/mo", "Growing audience"),
        ("Projected Leads (Month 7-12)",f"{roi['projected_leads_month_7_12']}/mo", "Established presence"),
        ("Close Rate (Industry Avg)",   f"{roi['projected_close_rate']*100:.0f}%", "HVAC industry standard"),
        ("Break-even Jobs Needed",      f"{roi['breakeven_jobs_per_month']}/mo",   "Just 1 HVAC job covers $2k!"),
        ("Projected Monthly Revenue (M6)", f"${roi['projected_monthly_revenue_month6']:,}", "7 leads × 60% × avg job mix"),
        ("Projected ROI at Month 6",    f"{roi['projected_roi_month6']}%",  "Net revenue / fee × 100"),
    ]
    for r, (metric, value, note) in enumerate(roi_items, roi_r):
        ws.cell(row=r, column=1, value=metric).font = Font(bold=True)
        ws.cell(row=r, column=2, value=value).alignment = Alignment(horizontal="center")
        ws.cell(row=r, column=2).font = Font(bold=True, color="FF0B2D6B")
        ws.cell(row=r, column=3, value=note)
        bg = GREEN_L if "ROI" in metric or "Revenue" in metric else (L_BLUE if r % 2 == 0 else "FFFFFFFF")
        for col in range(1, 4):
            ws.cell(row=r, column=col).fill = PatternFill("solid", fgColor=bg.lstrip("FF"))
            ws.cell(row=r, column=col).border = _thin_border()
        ws.row_dimensions[r].height = 22

    ws.column_dimensions["A"].width = 34
    ws.column_dimensions["B"].width = 22
    ws.column_dimensions["C"].width = 40


# ── Sheet 3: Content Calendar ──────────────────────────────────────────────────

def _build_calendar_sheet(ws, posts: list[dict], company: dict):
    ws.title = "Content Calendar"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:I1")
    ws["A1"] = f"📅  April 2026 Social Media Content Calendar  |  Legacy Mechanical  |  30 Posts"
    ws["A1"].font = Font(bold=True, size=14, color=WHITE)
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 40

    _header_row(ws, 2, [
        "Post #", "Date", "Day", "Category", "Platform",
        "Best Time", "Headline", "Template", "Image File"
    ], bg=NAVY_D, height=28)

    # Start from April 1, 2026 — distribute posts across the month
    start_date = date(2026, 4, 1)
    for i, post in enumerate(posts):
        post_date = start_date + timedelta(days=i)
        row = i + 3
        ws.cell(row=row, column=1, value=post["id"]).alignment = Alignment(horizontal="center")
        ws.cell(row=row, column=2, value=post_date.strftime("%b %d, %Y"))
        ws.cell(row=row, column=3, value=post.get("best_day", post_date.strftime("%A")))
        ws.cell(row=row, column=4, value=post.get("category", ""))
        ws.cell(row=row, column=5, value=post.get("platform", "Both"))
        ws.cell(row=row, column=6, value=post.get("best_time", "8:00 AM"))
        ws.cell(row=row, column=7, value=post.get("headline", ""))
        ws.cell(row=row, column=8, value=post.get("template", "service").capitalize())
        ws.cell(row=row, column=9,
                value=f"post_{post['id']:02}_{post.get('template','service')}.png")

        # Color-code by category
        cat = post.get("category", "Service Highlight")
        bg_hex, fg_hex = CATEGORY_COLORS.get(cat, ("FFE8EEFF", "FF0D1B2A"))
        for col in range(1, 10):
            cell = ws.cell(row=row, column=col)
            cell.fill = PatternFill("solid", fgColor=bg_hex)
            cell.font = Font(color=fg_hex, size=10)
            cell.border = _thin_border()
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws.row_dimensions[row].height = 22

    # Legend
    legend_r = len(posts) + 4
    ws.cell(row=legend_r, column=1, value="LEGEND:").font = Font(bold=True)
    for i, (cat, (bg, fg)) in enumerate(CATEGORY_COLORS.items()):
        c = ws.cell(row=legend_r + 1 + i, column=1, value=f"  {cat}")
        c.fill = PatternFill("solid", fgColor=bg)
        c.font = Font(bold=True, color=fg, size=10)
        c.border = _thin_border()

    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 14
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 26
    ws.column_dimensions["E"].width = 12
    ws.column_dimensions["F"].width = 12
    ws.column_dimensions["G"].width = 40
    ws.column_dimensions["H"].width = 14
    ws.column_dimensions["I"].width = 30


# ── Sheet 4: Post Library ──────────────────────────────────────────────────────

def _build_library_sheet(ws, posts: list[dict]):
    ws.title = "Post Library"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:G1")
    ws["A1"] = "📚  Complete Post Library — Full Captions, Hashtags & Details"
    ws["A1"].font = Font(bold=True, size=14, color=WHITE)
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 38

    _header_row(ws, 2, [
        "Post #", "Category", "Platform", "Full Caption", "Hashtags",
        "Call To Action", "Image Description"
    ], bg=NAVY_D, height=28)

    for i, post in enumerate(posts):
        row = i + 3
        ws.cell(row=row, column=1, value=post["id"]).alignment = Alignment(horizontal="center", vertical="top")
        ws.cell(row=row, column=2, value=post.get("category", ""))
        ws.cell(row=row, column=3, value=post.get("platform", "Both"))
        caption_cell = ws.cell(row=row, column=4, value=post.get("caption", ""))
        caption_cell.alignment = Alignment(wrap_text=True, vertical="top")
        hashtags = " ".join(post.get("hashtags", []))
        ht_cell = ws.cell(row=row, column=5, value=hashtags)
        ht_cell.alignment = Alignment(wrap_text=True, vertical="top")
        ws.cell(row=row, column=6, value=post.get("cta", ""))
        ws.cell(row=row, column=7, value=post.get("image_description", ""))
        ws.cell(row=row, column=7).alignment = Alignment(wrap_text=True, vertical="top")

        bg = L_BLUE if i % 2 == 0 else WHITE
        cat = post.get("category", "Service Highlight")
        cat_bg, cat_fg = CATEGORY_COLORS.get(cat, ("FFE8EEFF", "FF0D1B2A"))

        for col in range(1, 8):
            cell = ws.cell(row=row, column=col)
            if col == 2:
                cell.fill = PatternFill("solid", fgColor=cat_bg)
                cell.font = Font(bold=True, color=cat_fg, size=10)
            else:
                cell.fill = PatternFill("solid", fgColor=bg)
                cell.font = Font(size=10)
            cell.border = _thin_border()
        ws.row_dimensions[row].height = 80

    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 24
    ws.column_dimensions["C"].width = 12
    ws.column_dimensions["D"].width = 60
    ws.column_dimensions["E"].width = 45
    ws.column_dimensions["F"].width = 40
    ws.column_dimensions["G"].width = 35


# ── Sheet 5: Analytics & Targets ──────────────────────────────────────────────

def _build_analytics_sheet(ws, company: dict, analysis: dict):
    ws.title = "Analytics & Targets"
    ws.sheet_view.showGridLines = False

    ws.merge_cells("A1:F1")
    ws["A1"] = "📈  KPIs, Growth Targets & Revenue Projections"
    ws["A1"].font = Font(bold=True, size=14, color=WHITE)
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY)
    ws["A1"].alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 40

    # Platform-specific targets
    ws.merge_cells("A3:F3")
    ws["A3"] = "Platform Growth Targets"
    ws["A3"].font = Font(bold=True, size=12, color=WHITE)
    ws["A3"].fill = PatternFill("solid", fgColor=ORANGE)
    ws["A3"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[3].height = 26

    _header_row(ws, 4, ["Platform", "Current", "Month 3", "Month 6", "Month 12", "Strategy"], bg=NAVY_D)

    platform_data = [
        ("Facebook",  171,   600,   1500,  3000,  "Daily posts, local boosting, community groups"),
        ("Instagram", 846,   2000,  3500,  7500,  "Reels, Stories, hashtag strategy, geotags"),
        ("Google My Business", "Active", "20+ posts", "50+ posts", "100+ posts", "Photos, offers, Q&A responses"),
        ("Nextdoor",  "None", "Profile", "50 rec.", "200 rec.", "Neighborhood recommendations, service alerts"),
        ("YouTube",   "None", "Channel", "8 videos", "24 videos", "How-to tips, testimonials, seasonal guides"),
    ]
    for r, row_data in enumerate(platform_data, 5):
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=r, column=col, value=val)
            cell.border = _thin_border()
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            bg = L_BLUE if r % 2 == 0 else WHITE
            cell.fill = PatternFill("solid", fgColor=bg)
            if col in [3, 4, 5]:
                cell.font = Font(bold=True, color="FF0B2D6B")
        ws.row_dimensions[r].height = 30

    # Monthly KPIs
    kpi_r = 5 + len(platform_data) + 2
    ws.merge_cells(f"A{kpi_r}:F{kpi_r}")
    ws[f"A{kpi_r}"] = "Monthly KPI Targets (per month)"
    ws[f"A{kpi_r}"].font = Font(bold=True, size=12, color=WHITE)
    ws[f"A{kpi_r}"].fill = PatternFill("solid", fgColor=NAVY)
    ws[f"A{kpi_r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[kpi_r].height = 26
    kpi_r += 1

    _header_row(ws, kpi_r, ["KPI", "Baseline (Now)", "Month 3", "Month 6", "Month 12", "Notes"], bg=NAVY_D)
    kpi_r += 1

    kpis = [
        ("Posts Published",       "0",  30,    30,    30,    "Full calendar every month"),
        ("Total Reach",          "~500", 8000,  25000, 60000, "Organic + minimal paid"),
        ("Profile Visits",       "~10",  500,   1500,  4000,  "From post engagement"),
        ("Website Clicks",       "~5",   150,   400,   1000,  "Link in bio + swipe up"),
        ("Leads Generated",       "0",   3,     8,     15,    "DMs + call tracking"),
        ("Jobs Booked",           "0",   2,     5,     10,    "60% close rate"),
        ("Revenue from Social",   "$0", "$3.5k","$14k","$35k", "Conservative estimates"),
        ("Cost per Lead",         "—",  "$200", "$100", "$67", "Fee ÷ leads"),
        ("ROI",                   "—",   75,    600,   1650,  "% return on $2k/mo fee"),
    ]
    for r, row_data in enumerate(kpis, kpi_r):
        for col, val in enumerate(row_data, 1):
            cell = ws.cell(row=r, column=col, value=val)
            cell.border = _thin_border()
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            bg = GREEN_L if "Revenue" in str(row_data[0]) or "ROI" in str(row_data[0]) else \
                 (L_BLUE if r % 2 == 0 else WHITE)
            cell.fill = PatternFill("solid", fgColor=bg.lstrip("FF"))
            if col in [3, 4, 5] and isinstance(val, (int, float)):
                cell.font = Font(bold=True, color="FF28A745")
        ws.row_dimensions[r].height = 24

    # Content mix note
    note_r = kpi_r + len(kpis) + 2
    ws.merge_cells(f"A{note_r}:F{note_r}")
    ws[f"A{note_r}"] = "📌  CONTENT MIX: 8 Service | 7 Educational | 5 Testimonial | 4 Promo | 3 Emergency | 3 Culture"
    ws[f"A{note_r}"].font = Font(bold=True, size=11, color=WHITE)
    ws[f"A{note_r}"].fill = PatternFill("solid", fgColor=ORANGE)
    ws[f"A{note_r}"].alignment = Alignment(horizontal="center")
    ws.row_dimensions[note_r].height = 26

    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 16
    ws.column_dimensions["C"].width = 14
    ws.column_dimensions["D"].width = 14
    ws.column_dimensions["E"].width = 14
    ws.column_dimensions["F"].width = 40


# ── Main builder ───────────────────────────────────────────────────────────────

def create_spreadsheet(company: dict, posts: list[dict], assets: list[dict]) -> str:
    from config.settings import CANDIDATE_ANALYSIS

    wb = Workbook()
    wb.remove(wb.active)  # remove default sheet

    # Build all sheets
    _build_profile_sheet(wb.create_sheet(), company)
    _build_analysis_sheet(wb.create_sheet(), CANDIDATE_ANALYSIS)
    _build_calendar_sheet(wb.create_sheet(), posts, company)
    _build_library_sheet(wb.create_sheet(), posts)
    _build_analytics_sheet(wb.create_sheet(), company, CANDIDATE_ANALYSIS)

    # Save
    output_dir = Path("output/data")
    output_dir.mkdir(parents=True, exist_ok=True)
    out_path = output_dir / "Legacy_Mechanical_Social_Media_Strategy.xlsx"
    wb.save(str(out_path))
    print(f"  ✓ Spreadsheet saved: {out_path}")
    return str(out_path)
