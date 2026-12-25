#!/usr/bin/env python3
"""Generate CampusKit's visual 4-page architecture & blueprint PDF using ReportLab."""

from __future__ import annotations

from pathlib import Path

from reportlab.graphics.shapes import Circle, Drawing, Line, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_PDF = ROOT_DIR / "docs" / "CampusKit-Blueprint.pdf"

NAVY = colors.HexColor("#0B1120")
SLATE = colors.HexColor("#1E293B")
MUTED = colors.HexColor("#475569")
LIGHT_BG = colors.HexColor("#F8FAFC")
SOFT_BLUE = colors.HexColor("#EFF6FF")
CYAN = colors.HexColor("#0284C7")
GREEN = colors.HexColor("#16A34A")
BORDER = colors.HexColor("#CBD5E1")


def _draw_cover_banner() -> Drawing:
    """Create a dark hero banner with CampusKit title and platform pills."""
    w, h = 174 * mm, 42 * mm
    d = Drawing(w, h)
    d.add(Rect(0, 0, w, h, rx=8, ry=8, fillColor=NAVY, strokeColor=CYAN, strokeWidth=1.2))
    d.add(Rect(0, 0, 5 * mm, h, rx=2, ry=2, fillColor=CYAN, strokeColor=None))
    d.add(String(12 * mm, 29 * mm, "CAMPUSKIT — OPEN-SOURCE STUDENT SUPER-REPO", fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.HexColor("#38BDF8")))
    d.add(String(12 * mm, 19.5 * mm, "Agent Skills + Terminal CLI + Offline Web App", fontName="Helvetica-Bold", fontSize=16.5, fillColor=colors.white))
    d.add(String(12 * mm, 11.5 * mm, "One unified toolkit for Windows, macOS, Linux & Mobile — featuring a First-Page Problem Window.", fontName="Helvetica", fontSize=9.2, fillColor=colors.HexColor("#CBD5E1")))
    d.add(String(12 * mm, 4.5 * mm, "Version 1.0 Blueprint   |   Zero Paid APIs   |   Offline-First Architecture", fontName="Helvetica-Bold", fontSize=8, fillColor=colors.HexColor("#4ADE80")))
    return d


def _draw_problem_window_mockup() -> Drawing:
    """Draw a visual wireframe of the First-Page Student Problem Drop Window."""
    w, h = 174 * mm, 64 * mm
    d = Drawing(w, h)
    # Outer window shell
    d.add(Rect(0, 0, w, h, rx=7, ry=7, fillColor=colors.HexColor("#0F172A"), strokeColor=CYAN, strokeWidth=1))
    d.add(Rect(0, h - 9 * mm, w, 9 * mm, rx=4, ry=4, fillColor=NAVY, strokeColor=None))
    # Traffic-light dots
    d.add(Circle(6 * mm, h - 4.5 * mm, 1.5 * mm, fillColor=colors.HexColor("#EF4444"), strokeColor=None))
    d.add(Circle(10.5 * mm, h - 4.5 * mm, 1.5 * mm, fillColor=colors.HexColor("#F59E0B"), strokeColor=None))
    d.add(Circle(15 * mm, h - 4.5 * mm, 1.5 * mm, fillColor=colors.HexColor("#22C55E"), strokeColor=None))
    d.add(String(22 * mm, h - 5.5 * mm, "First-Page Window: Campus Problem Drop Box (Live + Offline Sync)", fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.white))

    # Left pane: Submit Problem Form
    d.add(Rect(5 * mm, 5 * mm, 76 * mm, 46 * mm, rx=5, ry=5, fillColor=colors.HexColor("#162038"), strokeColor=colors.HexColor("#334155"), strokeWidth=0.7))
    d.add(String(9 * mm, 45 * mm, "1. Drop Your Campus Problem", fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.HexColor("#38BDF8")))
    for idx, lbl in enumerate(["Title: Portal rejects PDF > 250 KB", "Category: PDF & Docs  |  Urgency: High", "Platform: Web + Mobile + CLI"]):
        y = 36 * mm - idx * 8 * mm
        d.add(Rect(9 * mm, y, 68 * mm, 6 * mm, rx=2, ry=2, fillColor=NAVY, strokeColor=colors.HexColor("#334155"), strokeWidth=0.5))
        d.add(String(11 * mm, y + 1.8 * mm, lbl, fontName="Helvetica", fontSize=7.2, fillColor=colors.HexColor("#E2E8F0")))
    d.add(Rect(9 * mm, 8 * mm, 40 * mm, 7 * mm, rx=3, ry=3, fillColor=colors.HexColor("#22C55E"), strokeColor=None))
    d.add(String(12.5 * mm, 10.2 * mm, "Submit to Problem Board", fontName="Helvetica-Bold", fontSize=7.5, fillColor=NAVY))

    # Right pane: Live Feed + 1-Click Skill Export
    d.add(Rect(85 * mm, 5 * mm, 84 * mm, 46 * mm, rx=5, ry=5, fillColor=colors.HexColor("#162038"), strokeColor=colors.HexColor("#334155"), strokeWidth=0.7))
    d.add(String(89 * mm, 45 * mm, "2. Community Feed & 1-Click Skill Export", fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.HexColor("#4ADE80")))

    cards = [
        ("^ 42  [Shipped]  Portal rejects PDFs > 250 KB", "Action: [Generate Skill Prompt]  [GitHub Issue]"),
        ("^ 31  [Shipped]  Viva code cross-questioning", "Action: [Generate Skill Prompt]  [GitHub Issue]"),
        ("^ 19  [Planned]  Hostel 3GB Wi-Fi dataset cache", "Action: [Generate Skill Prompt]  [GitHub Issue]"),
    ]
    for idx, (top_txt, sub_txt) in enumerate(cards):
        cy = 32 * mm - idx * 12.5 * mm
        d.add(Rect(89 * mm, cy, 76 * mm, 10.5 * mm, rx=3, ry=3, fillColor=NAVY, strokeColor=colors.HexColor("#334155"), strokeWidth=0.5))
        d.add(String(91 * mm, cy + 6.2 * mm, top_txt, fontName="Helvetica-Bold", fontSize=7.1, fillColor=colors.white))
        d.add(String(91 * mm, cy + 2.2 * mm, sub_txt, fontName="Helvetica", fontSize=6.6, fillColor=colors.HexColor("#38BDF8")))
    return d


def _draw_architecture_diagram() -> Drawing:
    """Draw a 3-layer diagram showing One Shared Core powering Skills, CLI, and Web/Mobile."""
    w, h = 174 * mm, 66 * mm
    d = Drawing(w, h)
    d.add(Rect(0, 0, w, h, rx=6, ry=6, fillColor=LIGHT_BG, strokeColor=BORDER, strokeWidth=0.8))

    # Top row: 3 user surfaces
    surfaces = [
        (8 * mm, "AI Agent Skills", "skills/*/SKILL.md\nClaude · Codex · Gemini"),
        (64 * mm, "Terminal CLI", "bin/campuskit (.bat)\nWin · Mac · Linux · Termux"),
        (120 * mm, "Offline Web / PWA", "web/index.html + sw.js\nDesktop & Mobile Browsers"),
    ]
    for x, title, sub in surfaces:
        d.add(Rect(x, 42 * mm, 46 * mm, 18 * mm, rx=5, ry=5, fillColor=NAVY, strokeColor=CYAN, strokeWidth=1))
        d.add(String(x + 4 * mm, 53.5 * mm, title, fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white))
        for idx, line in enumerate(sub.split("\n")):
            d.add(String(x + 4 * mm, 48 * mm - idx * 4 * mm, line, fontName="Helvetica", fontSize=7.2, fillColor=colors.HexColor("#BAE6FD")))
        # Connector arrow down
        cx = x + 23 * mm
        d.add(Line(cx, 42 * mm, cx, 32 * mm, strokeColor=CYAN, strokeWidth=1.4))

    # Middle bar: Core Engine
    d.add(Rect(8 * mm, 18 * mm, 158 * mm, 14 * mm, rx=5, ry=5, fillColor=SOFT_BLUE, strokeColor=CYAN, strokeWidth=1))
    d.add(String(12 * mm, 26.5 * mm, "Unified CampusKit Engine (Pure Python 3 + Zero-Dependency Client JS)", fontName="Helvetica-Bold", fontSize=9.2, fillColor=NAVY))
    d.add(String(12 * mm, 21 * mm, "Problem Intake   |   Target-KB PDF Studio   |   CGPA-ROI Solver   |   VivaGrill Scanner   |   InternShield", fontName="Helvetica", fontSize=7.8, fillColor=SLATE))

    # Bottom row: Local Storage / Zero Cloud Lock-in
    d.add(Line(87 * mm, 18 * mm, 87 * mm, 12 * mm, strokeColor=GREEN, strokeWidth=1.4))
    d.add(Rect(24 * mm, 3 * mm, 126 * mm, 9 * mm, rx=4, ry=4, fillColor=colors.HexColor("#DCFCE7"), strokeColor=GREEN, strokeWidth=0.8))
    d.add(String(30 * mm, 6.2 * mm, "Local Data Layer: data/problems.json · data/scam_signals.json · Browser LocalStorage", fontName="Helvetica-Bold", fontSize=7.8, fillColor=colors.HexColor("#14532D")))
    return d


def _draw_flywheel_diagram() -> Drawing:
    """Draw the 4-step open-source problem-to-skill growth loop."""
    w, h = 174 * mm, 34 * mm
    d = Drawing(w, h)
    steps = [
        ("1. Drop Problem", "First-Page Window\nor CLI `problem add`"),
        ("2. Prioritize", "Student Upvotes\n& Urgency Triage"),
        ("3. Auto-Spec", "1-Click SKILL.md\n& GitHub Issue"),
        ("4. Ship Everywhere", "Skill + CLI Command\n+ Web Module"),
    ]
    for idx, (head, desc) in enumerate(steps):
        x = 2 * mm + idx * 44 * mm
        d.add(Rect(x, 4 * mm, 38 * mm, 26 * mm, rx=5, ry=5, fillColor=NAVY, strokeColor=CYAN, strokeWidth=0.9))
        d.add(String(x + 3.5 * mm, 23 * mm, head, fontName="Helvetica-Bold", fontSize=8.5, fillColor=colors.HexColor("#4ADE80")))
        for li, line in enumerate(desc.split("\n")):
            d.add(String(x + 3.5 * mm, 16 * mm - li * 4.5 * mm, line, fontName="Helvetica", fontSize=7.3, fillColor=colors.white))
        if idx < 3:
            d.add(Line(x + 38 * mm, 17 * mm, x + 44 * mm, 17 * mm, strokeColor=CYAN, strokeWidth=1.5))
    return d


def _add_page_footer(canvas, doc) -> None:
    """Render clean footer with page numbers."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(18 * mm, 11 * mm, "CampusKit Project Blueprint — Cross-Platform Student Skills, CLI & Offline Web App")
    canvas.drawRightString(192 * mm, 11 * mm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(output_path: Path = OUT_PDF) -> Path:
    """Build the 4-page CampusKit Blueprint PDF."""
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontSize=14, leading=18, textColor=NAVY, spaceBefore=10, spaceAfter=5)
    h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontSize=11, leading=14, textColor=CYAN, spaceBefore=8, spaceAfter=4)
    body = ParagraphStyle("Body", parent=styles["Normal"], fontSize=9.6, leading=14, textColor=SLATE, spaceAfter=6)
    bullet = ParagraphStyle("Bullet", parent=body, leftIndent=12, spaceAfter=4)
    th_style = ParagraphStyle("TH", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=8.4, leading=11, textColor=colors.white)
    cell_style = ParagraphStyle("Cell", parent=styles["Normal"], fontSize=8.2, leading=11.5, textColor=SLATE)
    cell_bold = ParagraphStyle("CellBold", parent=cell_style, fontName="Helvetica-Bold", textColor=NAVY)

    def _tbl(rows: list[list[str]], col_widths: list[float]) -> Table:
        wrapped = []
        for r_idx, row in enumerate(rows):
            styled_row = []
            for c_idx, val in enumerate(row):
                st = th_style if r_idx == 0 else (cell_bold if c_idx == 0 else cell_style)
                styled_row.append(Paragraph(val, st))
            wrapped.append(styled_row)
        tbl = Table(wrapped, colWidths=col_widths)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 6),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ]
            )
        )
        return tbl

    story = [
        _draw_cover_banner(),
        Spacer(1, 7 * mm),
        Paragraph("1. Creative Vision: Why One Unified Student Super-Repo?", h1),
        Paragraph(
            "College students currently juggle dozens of ad-heavy websites, fragile scripts, and disconnected GitHub clones "
            "for simple daily tasks: compressing assignment PDFs under 250 KB, calculating target CGPA leverage, preparing for "
            "brutal project vivas, and avoiding internship fee scams. <b>CampusKit</b> unifies these solutions into a single "
            "open-source repository shipping <b>AI Agent Skills</b>, a <b>Terminal CLI</b>, and an <b>Offline-First Web App</b>.",
            body,
        ),
        Paragraph("2. The First-Page Signature Feature: Student Problem Drop Window", h1),
        Paragraph(
            "Positioned directly at the top of Page 1, the interactive <b>Campus Problem Drop Window</b> lets any student report "
            "real campus bottlenecks in seconds. Submissions persist in the local JSON store (or browser storage offline), gather "
            "upvotes, and convert with one click into a ready-to-build <b>SKILL.md prompt</b> or <b>GitHub Issue draft</b>.",
            body,
        ),
        Spacer(1, 2 * mm),
        _draw_problem_window_mockup(),
        Spacer(1, 5 * mm),
        Paragraph(
            "<b>Key Differentiator:</b> Unlike static to-do apps or generic chat wrappers, every problem dropped on Page 1 feeds a "
            "living contributor pipeline that ships simultaneously to terminal users, mobile browsers, and AI coding agents.",
            body,
        ),
        PageBreak(),
        Paragraph("3. Cross-Platform Architecture & Zero-Lock-In Design", h1),
        Paragraph(
            "CampusKit separates core logic from presentation so students never get locked into one operating system or paid API:",
            body,
        ),
        Spacer(1, 2 * mm),
        _draw_architecture_diagram(),
        Spacer(1, 6 * mm),
        Paragraph("Platform Support Matrix", h2),
    ]

    os_table = _tbl(
        [
            ["Platform / Surface", "Entry Point", "Offline Support", "Key Capabilities"],
            ["Windows 10/11", "bin\\campuskit.bat / Web", "100% Offline", "Full CLI, PDF tools, local server, PWA"],
            ["macOS / Linux", "./bin/campuskit / Web", "100% Offline", "Native shell CLI, Viva scanner, PDF Studio"],
            ["Android / iOS Mobile", "Web App / Termux", "100% Offline (PWA)", "Camera scan to &lt;250KB PDF, Problem Window"],
            ["AI Coding Agents", "skills/*/SKILL.md", "Local Workspace", "Claude Code, Codex, Gemini CLI, Cursor"],
        ],
        col_widths=[38 * mm, 44 * mm, 32 * mm, 60 * mm],
    )
    story.extend(
        [
            os_table,
            Spacer(1, 6 * mm),
            Paragraph("Privacy &amp; Zero-Cloud Guarantee", h2),
            Paragraph(
                "All PDF compression, image contrast cleanup, repository scanning, and scam checks execute locally on the student's "
                "device. Sensitive mark sheets, ID cards, and lab projects never touch external third-party servers.",
                body,
            ),
            PageBreak(),
            Paragraph("4. Core Toolkits Included in Version 1.0", h1),
        ]
    )

    tools_table = _tbl(
        [
            ["Module &amp; Skill", "Problem Solved", "CLI &amp; Web Capabilities"],
            [
                "Problem Drop Window<br/>(problem-intake)",
                "Scattered WhatsApp/Reddit complaints never become tools.",
                "First-page submission box, search, upvotes, 1-click Skill Prompt &amp; GitHub Issue export.",
            ],
            [
                "Local PDF Studio<br/>(pdf-studio)",
                "Portals reject oversized PDFs; shady sites add watermarks.",
                "Whiteboard contrast cleaner, binary-search target-KB compressor, Markdown lab PDF, PDF inspector.",
            ],
            [
                "CGPA-ROI Optimizer<br/>(cgpa-roi-optimizer)",
                "Generic calculators ignore credit sensitivity.",
                "Required SGPA feasibility check + ranked course leverage per +1 grade jump.",
            ],
            [
                "VivaGrill Scanner<br/>(viva-grill)",
                "Examiners ask unpredictable questions on student repos.",
                "Inspects manifests, SQL/auth patterns, routes &amp; TODOs to generate targeted viva questions.",
            ],
            [
                "InternShield<br/>(internship-shield)",
                "Freshers fall for registration fee &amp; unpaid bond scams.",
                "Scores JDs offline against fee traps, consumer HR emails, referral quotas &amp; flagged lists.",
            ],
        ],
        col_widths=[38 * mm, 58 * mm, 78 * mm],
    )
    story.extend(
        [
            tools_table,
            Spacer(1, 7 * mm),
            Paragraph("5. Quick Terminal Command Reference", h1),
            Paragraph("&#8226; <b>Start Cross-Platform Web App:</b> <font name='Courier'>python3 cli/campuskit.py serve --port 8765</font>", bullet),
            Paragraph("&#8226; <b>Drop a Problem from CLI:</b> <font name='Courier'>./bin/campuskit problem add --title \"...\" --urgency High</font>", bullet),
            Paragraph("&#8226; <b>Scan Images to &lt;250KB PDF:</b> <font name='Courier'>./bin/campuskit pdf img2pdf s1.jpg -o out.pdf --max-kb 250 --clean-board</font>", bullet),
            Paragraph("&#8226; <b>Markdown Lab Report PDF:</b> <font name='Courier'>./bin/campuskit pdf md2pdf lab.md -o lab.pdf --title \"OS Lab\"</font>", bullet),
            Paragraph("&#8226; <b>Optimize CGPA Leverage:</b> <font name='Courier'>./bin/campuskit cgpa optimize --current-cgpa 7.4 --completed-credits 96 --target 8.0 --courses \"OS:4,DBMS:4\"</font>", bullet),
            Paragraph("&#8226; <b>Scan Repo for Viva:</b> <font name='Courier'>./bin/campuskit viva scan ./my-project</font>", bullet),
            Paragraph("&#8226; <b>Check Internship JD:</b> <font name='Courier'>./bin/campuskit scam check jd.txt</font>", bullet),
            PageBreak(),
            Paragraph("6. Community Flywheel: From Student Complaint to Working Tool", h1),
            Paragraph(
                "Instead of guessing what features to build, CampusKit embeds product discovery right on its landing page. "
                "Every pain point submitted by a student follows a transparent four-stage open-source loop:",
                body,
            ),
            Spacer(1, 3 * mm),
            _draw_flywheel_diagram(),
            Spacer(1, 7 * mm),
            Paragraph("7. Phased Roadmap & Future Extensions", h1),
            Paragraph("<b>Phase 1 (Shipped Now):</b> First-Page Problem Window, Offline Target-KB PDF Studio, Lab Report PDF Builder, CGPA-ROI Solver, VivaGrill Scanner, InternShield, 5 Agent Skills, and Automated Test Suite.", bullet),
            Paragraph("<b>Phase 2 (Next Campus Tools):</b> Hostel LAN P2P dataset cache (mDNS chunked transfer), Prerequisite DAG Graduation Simulator, and PDF Merge/Split/Reorder via local WASM.", bullet),
            Paragraph("<b>Phase 3 (Open-Source Ecosystem):</b> GitHub Actions PR auto-validation for new skills & scam signal entries, single-command `npx campuskit` installer, and campus-specific plugin packs.", bullet),
            Spacer(1, 6 * mm),
            Paragraph("8. Repository Verification & Quality Standards", h1),
            Paragraph(
                "Every module in CampusKit is designed with modular functions, strict offline fallbacks, and automated unit tests "
                "(<font name='Courier'>tests/test_campuskit.py</font>) validating PDF byte sizes, problem storage, CGPA bounds, "
                "repo AST/route scanning, and scam rule scoring across platforms.",
                body,
            ),
        ]
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=18 * mm,
        title="CampusKit Project Blueprint",
        author="CampusKit Contributors",
    )
    doc.build(story, onFirstPage=_add_page_footer, onLaterPages=_add_page_footer)
    return output_path


if __name__ == "__main__":
    generated = build_pdf()
    print(f"Generated {generated} ({generated.stat().st_size} bytes)")
