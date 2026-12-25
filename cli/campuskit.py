#!/usr/bin/env python3
"""CampusKit — Cross-platform Student Super-Repo CLI & Local Web Server."""

from __future__ import annotations

import argparse
import io
import json
import mimetypes
import os
import re
import struct
import sys
import threading
import urllib.parse
from datetime import datetime, timezone
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
WEB_DIR = ROOT_DIR / "web"
DOCS_DIR = ROOT_DIR / "docs"
PROBLEMS_FILE = DATA_DIR / "problems.json"
SCAM_SIGNALS_FILE = DATA_DIR / "scam_signals.json"

IGNORE_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "__pycache__",
    "dist",
    "build",
    "target",
    ".next",
}


_DATA_LOCK = threading.Lock()


def load_json(path: Path, default: dict[str, Any]) -> dict[str, Any]:
    """Load JSON from disk with a safe fallback when missing or empty."""
    if not path.exists():
        return dict(default)
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        return dict(default)
    data = json.loads(raw)
    if not isinstance(data, dict):
        return dict(default)
    return data


def save_json(path: Path, payload: dict[str, Any]) -> None:
    """Persist formatted JSON atomically using a temporary file and rename."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, path)


# ---------------------------------------------------------------------------
# Problem Intake (Matches First-Page Problem Window)
# ---------------------------------------------------------------------------

def add_problem(
    title: str,
    category: str,
    platform: str,
    urgency: str,
    description: str,
    author: str = "Anonymous",
    problems_file: Path = PROBLEMS_FILE,
) -> dict[str, Any]:
    """Validate and append a new student problem to problems.json."""
    clean_title = title.strip()
    clean_desc = description.strip()
    if not clean_title:
        raise ValueError("Problem title cannot be empty.")

    with _DATA_LOCK:
        store = load_json(problems_file, {"problems": []})
        items = store.setdefault("problems", [])
        next_num = 101 + len(items)
        existing_ids = {item.get("id") for item in items}
        while f"prob-{next_num}" in existing_ids:
            next_num += 1

        entry = {
            "id": f"prob-{next_num}",
            "title": clean_title,
            "category": category.strip() or "General",
            "platform": platform.strip() or "Web + CLI",
            "urgency": urgency.strip() or "Medium",
            "description": clean_desc or clean_title,
            "author": author.strip() or "Anonymous",
            "votes": 1,
            "status": "Open",
            "createdAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }
        items.insert(0, entry)
        save_json(problems_file, store)
    return entry


def vote_problem(problem_id: str, problems_file: Path = PROBLEMS_FILE) -> dict[str, Any]:
    """Increment vote count for a stored student problem."""
    with _DATA_LOCK:
        store = load_json(problems_file, {"problems": []})
        for item in store.get("problems", []):
            if item.get("id") == problem_id:
                item["votes"] = int(item.get("votes", 0)) + 1
                save_json(problems_file, store)
                return item
    raise KeyError(f"Problem '{problem_id}' not found.")


def export_problem(problem_id: str, fmt: str, problems_file: Path = PROBLEMS_FILE) -> str:
    """Format a stored problem as a GitHub issue markdown body or Agent Skill prompt."""
    store = load_json(problems_file, {"problems": []})
    match = next((p for p in store.get("problems", []) if p.get("id") == problem_id), None)
    if not match:
        raise KeyError(f"Problem '{problem_id}' not found.")

    if fmt == "github-issue":
        return (
            f"### Student Problem ({match['id']})\n"
            f"- **Title:** {match['title']}\n"
            f"- **Category:** {match['category']}\n"
            f"- **Target Platform:** {match['platform']}\n"
            f"- **Urgency:** {match['urgency']}\n\n"
            f"### Details\n{match['description']}\n"
        )

    slug = re.sub(r"[^a-z0-9]+", "-", match["title"].lower()).strip("-")[:40] or "student-tool"
    return (
        f"Create a new CampusKit skill `{slug}` for Windows/macOS/Linux/Mobile.\n"
        f"Problem ({match['id']}): {match['title']}\n"
        f"Category: {match['category']} | Platform: {match['platform']}\n"
        f"Requirements:\n- {match['description']}\n"
        f"Deliverables: skills/{slug}/SKILL.md, CLI command in cli/campuskit.py, and web tab module.\n"
    )


# ---------------------------------------------------------------------------
# PDF Studio (Image-to-Target-KB PDF, Markdown-to-PDF, PDF Inspector)
# ---------------------------------------------------------------------------

def _build_minimal_jpeg_pdf(jpeg_frames: list[tuple[bytes, int, int]]) -> bytes:
    """Assemble a valid multi-page PDF 1.4 embedding JPEG streams without external PDF deps."""
    objects: list[bytes] = []
    page_ids: list[int] = []

    # Reserve object 1 = Catalog, object 2 = Pages
    objects.append(b"")  # placeholder 1
    objects.append(b"")  # placeholder 2

    for idx, (jpg_bytes, width_px, height_px) in enumerate(jpeg_frames):
        # Fit into A4-ish points (595 x 842) preserving aspect ratio with margin
        max_w, max_h = 555.0, 802.0
        scale = min(max_w / max(width_px, 1), max_h / max(height_px, 1))
        draw_w = round(width_px * scale, 2)
        draw_h = round(height_px * scale, 2)
        x_off = round((595.0 - draw_w) / 2.0, 2)
        y_off = round((842.0 - draw_h) / 2.0, 2)

        img_obj_num = len(objects) + 1
        objects.append(
            (
                f"<< /Type /XObject /Subtype /Image /Width {width_px} /Height {height_px} "
                f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode "
                f"/Length {len(jpg_bytes)} >>\nstream\n"
            ).encode("ascii")
            + jpg_bytes
            + b"\nendstream"
        )

        content_stream = f"q {draw_w} 0 0 {draw_h} {x_off} {y_off} cm /Im{idx} Do Q\n".encode("ascii")
        content_obj_num = len(objects) + 1
        objects.append(
            f"<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
            + content_stream
            + b"endstream"
        )

        page_obj_num = len(objects) + 1
        page_ids.append(page_obj_num)
        objects.append(
            (
                f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
                f"/Resources << /XObject << /Im{idx} {img_obj_num} 0 R >> >> "
                f"/Contents {content_obj_num} 0 R >>"
            ).encode("ascii")
        )

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = f"<< /Type /Pages /Kids [ {kids} ] /Count {len(page_ids)} >>".encode("ascii")

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{obj_num} 0 obj\n".encode("ascii"))
        out.extend(body)
        out.extend(b"\nendobj\n")

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    out.extend(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return bytes(out)


def _encode_images_with_pillow(
    image_paths: list[Path],
    quality: int,
    max_dim: int,
    clean_board: bool,
) -> list[tuple[bytes, int, int]]:
    """Preprocess and JPEG-encode images using Pillow."""
    from PIL import Image, ImageEnhance, ImageOps

    frames: list[tuple[bytes, int, int]] = []
    for path in image_paths:
        with Image.open(path) as img:
            work = ImageOps.exif_transpose(img).convert("RGB")
            if clean_board:
                gray = ImageOps.grayscale(work)
                contrasted = ImageOps.autocontrast(gray, cutoff=2)
                sharp = ImageEnhance.Sharpness(contrasted).enhance(1.5)
                work = sharp.convert("RGB")
            if max(work.size) > max_dim:
                work.thumbnail((max_dim, max_dim))
            buf = io.BytesIO()
            work.save(buf, format="JPEG", quality=quality, optimize=True)
            frames.append((buf.getvalue(), work.width, work.height))
    return frames


def _read_jpeg_dimensions(jpg_bytes: bytes) -> tuple[int, int]:
    """Read SOF0/SOF2 pixel dimensions from raw JPEG bytes without Pillow."""
    i = 2
    while i + 9 < len(jpg_bytes):
        if jpg_bytes[i] != 0xFF:
            i += 1
            continue
        marker = jpg_bytes[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", jpg_bytes[i + 5 : i + 9])
            return width, height
        if marker in (0xD8, 0xD9, 0x01) or (0xD0 <= marker <= 0xD7):
            i += 2
            continue
        seg_len = struct.unpack(">H", jpg_bytes[i + 2 : i + 4])[0]
        i += 2 + seg_len
    return 1200, 1600


def images_to_pdf(
    image_paths: list[Path],
    output_pdf: Path,
    max_kb: int | None = None,
    clean_board: bool = False,
) -> dict[str, Any]:
    """Convert images into a PDF, optionally compressing under an exact KB target."""
    if not image_paths:
        raise ValueError("Provide at least one input image.")
    for img_path in image_paths:
        if not img_path.exists():
            raise FileNotFoundError(f"Image not found: {img_path}")

    has_pillow = True
    try:
        import PIL  # noqa: F401
    except ImportError:
        has_pillow = False

    if not has_pillow:
        raw_frames: list[tuple[bytes, int, int]] = []
        for p in image_paths:
            data = p.read_bytes()
            if not data.startswith(b"\xff\xd8"):
                raise RuntimeError("Pillow is required for non-JPEG images or compression.")
            w, h = _read_jpeg_dimensions(data)
            raw_frames.append((data, w, h))
        pdf_bytes = _build_minimal_jpeg_pdf(raw_frames)
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        output_pdf.write_bytes(pdf_bytes)
        return {
            "output": str(output_pdf),
            "pages": len(image_paths),
            "bytes": len(pdf_bytes),
            "kb": round(len(pdf_bytes) / 1024.0, 2),
            "quality": 100,
        }

    # Search quality & resolution scale when --max-kb is set
    chosen_bytes = b""
    chosen_quality = 85
    chosen_dim = 1800
    target_bytes = max_kb * 1024 if max_kb else None

    if target_bytes is None:
        frames = _encode_images_with_pillow(image_paths, quality=85, max_dim=1800, clean_board=clean_board)
        chosen_bytes = _build_minimal_jpeg_pdf(frames)
    else:
        for max_dim in (1800, 1400, 1100, 850, 650):
            low, high = 20, 90
            best_for_dim: tuple[int, bytes] | None = None
            while low <= high:
                mid = (low + high) // 2
                frames = _encode_images_with_pillow(
                    image_paths, quality=mid, max_dim=max_dim, clean_board=clean_board
                )
                candidate = _build_minimal_jpeg_pdf(frames)
                if len(candidate) <= target_bytes:
                    best_for_dim = (mid, candidate)
                    low = mid + 5
                else:
                    high = mid - 5
            if best_for_dim is not None:
                chosen_quality, chosen_bytes = best_for_dim
                chosen_dim = max_dim
                break
        if not chosen_bytes:
            frames = _encode_images_with_pillow(image_paths, quality=18, max_dim=550, clean_board=clean_board)
            chosen_bytes = _build_minimal_jpeg_pdf(frames)
            chosen_quality, chosen_dim = 18, 550

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    output_pdf.write_bytes(chosen_bytes)
    return {
        "output": str(output_pdf),
        "pages": len(image_paths),
        "bytes": len(chosen_bytes),
        "kb": round(len(chosen_bytes) / 1024.0, 2),
        "quality": chosen_quality,
        "max_dim": chosen_dim,
        "under_limit": target_bytes is None or len(chosen_bytes) <= target_bytes,
    }


def _build_minimal_text_pdf(title: str, author: str, raw_text: str) -> bytes:
    """Zero-dependency fallback text PDF 1.4 writer when ReportLab is unavailable."""
    lines = [title, f"Author: {author}", "-" * 64, ""]
    for raw_line in raw_text.splitlines():
        clean = raw_line.encode("latin-1", "replace").decode("latin-1")
        while len(clean) > 84:
            lines.append(clean[:84])
            clean = clean[84:]
        lines.append(clean)

    pages_lines = [lines[i : i + 46] for i in range(0, max(1, len(lines)), 46)]
    objects: list[bytes] = [b"", b"", b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    page_ids: list[int] = []

    for page_lines in pages_lines:
        ops = ["BT", "/F1 10.5 Tf", "50 790 Td", "15 TL"]
        for idx, line in enumerate(page_lines):
            escaped = line.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            if idx == 0:
                ops.append(f"({escaped}) Tj")
            else:
                ops.append(f"T* ({escaped}) Tj")
        ops.append("ET")
        stream_bytes = ("\n".join(ops) + "\n").encode("latin-1")
        c_id = len(objects) + 1
        objects.append(f"<< /Length {len(stream_bytes)} >>\nstream\n".encode("ascii") + stream_bytes + b"endstream")
        p_id = len(objects) + 1
        page_ids.append(p_id)
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 3 0 R >> >> /Contents {c_id} 0 R >>".encode("ascii")
        )

    kids = " ".join(f"{pid} 0 R" for pid in page_ids)
    objects[0] = b"<< /Type /Catalog /Pages 2 0 R >>"
    objects[1] = f"<< /Type /Pages /Kids [ {kids} ] /Count {len(page_ids)} >>".encode("ascii")

    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj_num, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out.extend(f"{obj_num} 0 obj\n".encode("ascii") + body + b"\nendobj\n")
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii"))
    return bytes(out)


def markdown_to_pdf(
    md_path: Path,
    output_pdf: Path,
    title: str | None = None,
    author: str | None = None,
) -> dict[str, Any]:
    """Render a clean academic PDF from a Markdown file using ReportLab (with zero-dep fallback)."""
    if not md_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {md_path}")

    raw_text = md_path.read_text(encoding="utf-8")
    doc_title = title or md_path.stem.replace("-", " ").replace("_", " ").title()
    doc_author = author or "CampusKit Student"

    try:
        from xml.sax.saxutils import escape

        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer
    except ImportError:
        pdf_bytes = _build_minimal_text_pdf(doc_title, doc_author, raw_text)
        output_pdf.parent.mkdir(parents=True, exist_ok=True)
        output_pdf.write_bytes(pdf_bytes)
        return {"output": str(output_pdf), "bytes": len(pdf_bytes), "kb": round(len(pdf_bytes) / 1024.0, 2), "engine": "builtin-fallback"}

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CKTitle", parent=styles["Title"], fontSize=20, leading=24, textColor=colors.HexColor("#0F172A")
    )
    meta_style = ParagraphStyle(
        "CKMeta", parent=styles["Normal"], fontSize=9.5, textColor=colors.HexColor("#475569"), spaceAfter=14
    )
    h1_style = ParagraphStyle(
        "CKH1", parent=styles["Heading1"], fontSize=14, leading=18, textColor=colors.HexColor("#1E3A8A"), spaceBefore=10, spaceAfter=4
    )
    h2_style = ParagraphStyle(
        "CKH2", parent=styles["Heading2"], fontSize=11.5, leading=15, textColor=colors.HexColor("#0F766E"), spaceBefore=8, spaceAfter=3
    )
    body_style = ParagraphStyle(
        "CKBody", parent=styles["Normal"], fontSize=10, leading=14.5, textColor=colors.HexColor("#1E293B"), spaceAfter=5
    )
    code_style = ParagraphStyle(
        "CKCode",
        parent=styles["Code"],
        fontSize=8.5,
        leading=11,
        backColor=colors.HexColor("#F1F5F9"),
        leftIndent=6,
        rightIndent=6,
        spaceBefore=4,
        spaceAfter=6,
    )

    story: list[Any] = [
        Paragraph(escape(doc_title), title_style),
        Paragraph(f"Author: {escape(doc_author)} &nbsp;|&nbsp; Generated offline by CampusKit PDF Studio", meta_style),
    ]

    in_code = False
    code_buf: list[str] = []
    for line in raw_text.splitlines():
        if line.strip().startswith("```"):
            if in_code:
                story.append(Preformatted("\n".join(code_buf), code_style))
                code_buf.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_buf.append(line)
            continue

        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 4))
        elif stripped.startswith("# "):
            story.append(Paragraph(escape(stripped[2:]), h1_style))
        elif stripped.startswith("## ") or stripped.startswith("### "):
            heading_txt = stripped.lstrip("#").strip()
            story.append(Paragraph(escape(heading_txt), h2_style))
        elif stripped.startswith("- ") or stripped.startswith("* "):
            story.append(Paragraph(f"&bull; {escape(stripped[2:])}", body_style))
        else:
            story.append(Paragraph(escape(stripped), body_style))

    if code_buf:
        story.append(Preformatted("\n".join(code_buf), code_style))

    output_pdf.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(output_pdf),
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=doc_title,
        author=doc_author,
    )
    doc.build(story)
    size_bytes = output_pdf.stat().st_size
    return {"output": str(output_pdf), "bytes": size_bytes, "kb": round(size_bytes / 1024.0, 2)}


def inspect_pdf(pdf_path: Path) -> dict[str, Any]:
    """Inspect basic PDF metadata, version, size, and page markers locally."""
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")
    raw = pdf_path.read_bytes()
    header_match = re.match(rb"%PDF-(\d\.\d)", raw[:16])
    version = header_match.group(1).decode("ascii") if header_match else "unknown"
    page_markers = len(re.findall(rb"/Type\s*/Page\b", raw))
    has_images = b"/Subtype /Image" in raw or b"/Subtype/Image" in raw
    has_objstm = b"/ObjStm" in raw
    is_encrypted = b"/Encrypt" in raw
    return {
        "file": str(pdf_path),
        "version": version,
        "bytes": len(raw),
        "kb": round(len(raw) / 1024.0, 2),
        "estimated_pages": max(page_markers, 1 if raw.startswith(b"%PDF") else 0),
        "contains_embedded_images": has_images,
        "compressed_object_streams": has_objstm,
        "encrypted": is_encrypted,
    }


# ---------------------------------------------------------------------------
# CGPA-ROI Optimizer
# ---------------------------------------------------------------------------

def parse_courses_spec(spec: str) -> list[tuple[str, float]]:
    """Parse 'OS:4,DBMS:4,Lab:1' into typed (course_name, credits) pairs."""
    courses: list[tuple[str, float]] = []
    for raw_part in spec.split(","):
        part = raw_part.strip()
        if not part:
            continue
        if ":" not in part:
            raise ValueError(f"Invalid course spec '{part}'. Use Name:Credits (e.g. OS:4).")
        name, credit_str = part.split(":", 1)
        credits = float(credit_str.strip())
        if credits <= 0:
            raise ValueError(f"Credits must be positive for '{name}'.")
        courses.append((name.strip(), credits))
    if not courses:
        raise ValueError("Provide at least one upcoming course.")
    return courses


def optimize_cgpa(
    current_cgpa: float,
    completed_credits: float,
    target_cgpa: float,
    courses: list[tuple[str, float]],
) -> dict[str, Any]:
    """Compute required SGPA and marginal CGPA leverage per course."""
    if not (0.0 <= current_cgpa <= 10.0) or not (0.0 <= target_cgpa <= 10.0):
        raise ValueError("CGPA values must be between 0 and 10.")
    if completed_credits < 0:
        raise ValueError("Completed credits cannot be negative.")

    upcoming_credits = sum(c for _, c in courses)
    total_credits = completed_credits + upcoming_credits
    needed_total_points = target_cgpa * total_credits
    earned_points = current_cgpa * completed_credits
    needed_upcoming_points = needed_total_points - earned_points
    required_sgpa = round(needed_upcoming_points / upcoming_credits, 3)

    if required_sgpa <= 0:
        status = "ALREADY_MET"
    elif required_sgpa <= 9.0:
        status = "ACHIEVABLE"
    elif required_sgpa <= 10.0:
        status = "STRETCH"
    else:
        status = "MATHEMATICALLY_IMPOSSIBLE"

    ranked = []
    for name, cred in courses:
        gain_per_grade = round(cred / total_credits, 4)
        ranked.append(
            {
                "course": name,
                "credits": cred,
                "cgpa_gain_per_plus1_grade": gain_per_grade,
                "share_of_semester_pct": round((cred / upcoming_credits) * 100.0, 1),
            }
        )
    ranked.sort(key=lambda r: r["cgpa_gain_per_plus1_grade"], reverse=True)

    return {
        "current_cgpa": current_cgpa,
        "completed_credits": completed_credits,
        "upcoming_credits": upcoming_credits,
        "target_cgpa": target_cgpa,
        "required_sgpa": max(0.0, required_sgpa),
        "max_possible_cgpa": round((earned_points + 10.0 * upcoming_credits) / total_credits, 3),
        "status": status,
        "leverage_ranking": ranked,
    }


# ---------------------------------------------------------------------------
# VivaGrill — Local Codebase Scanner
# ---------------------------------------------------------------------------

def scan_repo_for_viva(target_dir: Path) -> dict[str, Any]:
    """Scan a local project folder and generate tailored viva cross-questions."""
    if not target_dir.exists() or not target_dir.is_dir():
        raise FileNotFoundError(f"Directory not found: {target_dir}")

    manifests: list[str] = []
    dependencies: list[str] = []
    ext_counts: dict[str, int] = {}
    routes_found: list[str] = []
    todos: list[str] = []
    uses_sql = False
    uses_auth = False
    total_files = 0

    for root, dirs, files in os.walk(target_dir):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and d != "tests"]
        for fname in files:
            total_files += 1
            fpath = Path(root) / fname
            ext = fpath.suffix.lower() or "(no-ext)"
            ext_counts[ext] = ext_counts.get(ext, 0) + 1

            if fname in {"package.json", "requirements.txt", "pyproject.toml", "Cargo.toml", "go.mod"}:
                manifests.append(str(fpath.relative_to(target_dir)))
                try:
                    text = fpath.read_text(encoding="utf-8", errors="ignore")
                    if fname == "package.json":
                        pkg = json.loads(text)
                        dependencies.extend(list(pkg.get("dependencies", {}).keys())[:15])
                    elif fname == "requirements.txt":
                        for line in text.splitlines():
                            pkg_name = re.split(r"[=<>!~]", line.strip())[0]
                            if pkg_name and not pkg_name.startswith("#"):
                                dependencies.append(pkg_name)
                except Exception:
                    pass

            if ext in {".py", ".js", ".ts", ".jsx", ".tsx", ".go", ".rs", ".java"}:
                try:
                    src = fpath.read_text(encoding="utf-8", errors="ignore")[:30000]
                except Exception:
                    continue
                if re.search(r"\b(SELECT|INSERT|CREATE TABLE|sqlite|postgres|mongodb|mongoose)\b", src, re.I):
                    uses_sql = True
                if re.search(r"\b(jwt|bcrypt|oauth|password|session|hashlib|hmac)\b", src, re.I):
                    uses_auth = True
                for match in re.findall(r"""(?:app|router)\.(?:get|post|put|delete)\(['"]([^'"]+)['"]""", src):
                    if len(routes_found) < 12:
                        routes_found.append(match)
                for line_no, line in enumerate(src.splitlines(), start=1):
                    if re.search(r"(?:#|//)\s*(?:TODO|FIXME)\b", line):
                        if len(todos) < 8:
                            todos.append(f"{fpath.relative_to(target_dir)}:{line_no}")

    questions: list[dict[str, str]] = [
        {
            "category": "Architecture",
            "question": f"Why did you choose this stack ({', '.join(dependencies[:6]) or 'standard library'}) over simpler alternatives, and where is the single point of failure?",
        },
        {
            "category": "Scalability",
            "question": "If 5,000 concurrent students hit this simultaneously during campus submission hour, which bottleneck breaks first?",
        },
    ]
    if uses_sql:
        questions.append(
            {
                "category": "Database",
                "question": "Show how you prevent SQL/NoSQL injection and handle concurrent writes or locking in your database layer.",
            }
        )
    if uses_auth:
        questions.append(
            {
                "category": "Security",
                "question": "How are secrets/tokens stored and validated? What happens if a token is stolen or expires mid-request?",
            }
        )
    if routes_found:
        questions.append(
            {
                "category": "API Endpoints",
                "question": f"Walk through validation and error handling for route '{routes_found[0]}' on malformed or oversized payloads.",
            }
        )
    if todos:
        questions.append(
            {
                "category": "Unfinished Code",
                "question": f"There is an unresolved TODO/FIXME at {todos[0]} — what edge case is currently unimplemented there?",
            }
        )

    return {
        "repo": str(target_dir),
        "total_files": total_files,
        "manifests": manifests,
        "dependencies": sorted(set(dependencies)),
        "top_extensions": dict(sorted(ext_counts.items(), key=lambda x: x[1], reverse=True)[:8]),
        "routes_detected": routes_found,
        "todos_detected": todos,
        "viva_questions": questions,
    }


# ---------------------------------------------------------------------------
# InternShield — Objective Scam Red-Flag Scanner
# ---------------------------------------------------------------------------

def check_internship_text(text: str, signals_file: Path = SCAM_SIGNALS_FILE) -> dict[str, Any]:
    """Score an internship/job description against offline community red-flag heuristics."""
    config = load_json(signals_file, {"rules": [], "known_flagged_examples": []})
    lowered = text.lower()
    matched: list[dict[str, Any]] = []
    score = 0

    for rule in config.get("rules", []):
        hits = [pat for pat in rule.get("patterns", []) if pat.lower() in lowered]
        if hits:
            score += int(rule.get("weight", 15))
            matched.append(
                {
                    "id": rule["id"],
                    "severity": rule["severity"],
                    "label": rule["label"],
                    "matched_phrases": hits,
                    "advice": rule["advice"],
                }
            )

    flagged_names = [name for name in config.get("known_flagged_examples", []) if name.lower() in lowered]
    if flagged_names:
        score += 35
        matched.append(
            {
                "id": "community_list",
                "severity": "HIGH",
                "label": "Matches Community-Flagged Name in Local List",
                "matched_phrases": flagged_names,
                "advice": "Search r/Btechtards and r/developersIndia for student experiences before applying.",
            }
        )

    bounded_score = min(score, 100)
    if bounded_score >= 45:
        verdict = "HIGH_RISK"
    elif bounded_score >= 20:
        verdict = "VERIFY_CAREFULLY"
    else:
        verdict = "LOW_RISK"

    return {
        "verdict": verdict,
        "risk_score": bounded_score,
        "signals_triggered": len(matched),
        "matches": matched,
    }


# ---------------------------------------------------------------------------
# Local Cross-Platform Web App + Live API Server
# ---------------------------------------------------------------------------

class CampusKitHandler(BaseHTTPRequestHandler):
    """Serves static Web App assets and local JSON APIs for Problem Intake & tools."""

    server_version = "CampusKit/1.0"

    def _send_json(self, status: int, payload: Any) -> None:
        raw = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(raw)

    def _read_json_body(self) -> dict[str, Any]:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError as exc:
            raise ValueError("Invalid Content-Length header.") from exc
        if length <= 0 or length > 1_000_000:
            raise ValueError("Request body empty or too large.")
        raw = self.rfile.read(length)
        parsed = json.loads(raw.decode("utf-8"))
        if not isinstance(parsed, dict):
            raise ValueError("JSON request body must be an object.")
        return parsed

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/api/problems":
            self._send_json(HTTPStatus.OK, load_json(PROBLEMS_FILE, {"problems": []}))
            return
        if path == "/api/scam-signals":
            self._send_json(HTTPStatus.OK, load_json(SCAM_SIGNALS_FILE, {"rules": []}))
            return
        if path in ("/api/blueprint", "/CampusKit-Blueprint.pdf"):
            pdf_file = DOCS_DIR / "CampusKit-Blueprint.pdf"
            if not pdf_file.exists():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Blueprint PDF not found."})
                return
            data = pdf_file.read_bytes()
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", 'inline; filename="CampusKit-Blueprint.pdf"')
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        web_root = WEB_DIR.resolve()
        file_path = (web_root / rel).resolve()
        if not file_path.is_relative_to(web_root) or not file_path.is_file():
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
            return

        mime, _ = mimetypes.guess_type(str(file_path))
        content_type = mime or "application/octet-stream"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type = f"{content_type}; charset=utf-8"
        data = file_path.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        try:
            body = self._read_json_body()
            if parsed.path == "/api/problems":
                entry = add_problem(
                    title=str(body.get("title", "")),
                    category=str(body.get("category", "General")),
                    platform=str(body.get("platform", "Web + CLI")),
                    urgency=str(body.get("urgency", "Medium")),
                    description=str(body.get("description", "")),
                    author=str(body.get("author", "Anonymous")),
                )
                self._send_json(HTTPStatus.CREATED, {"problem": entry})
                return

            if parsed.path == "/api/problems/vote":
                pid = str(body.get("id", ""))
                updated = vote_problem(pid)
                self._send_json(HTTPStatus.OK, {"problem": updated})
                return

            if parsed.path == "/api/scam-check":
                result = check_internship_text(str(body.get("text", "")))
                self._send_json(HTTPStatus.OK, result)
                return

            if parsed.path == "/api/cgpa/optimize":
                courses = parse_courses_spec(str(body.get("courses", "")))
                result = optimize_cgpa(
                    float(body["current_cgpa"]),
                    float(body["completed_credits"]),
                    float(body["target_cgpa"]),
                    courses,
                )
                self._send_json(HTTPStatus.OK, result)
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Unknown API endpoint"})
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def run_server(host: str, port: int) -> None:
    """Start CampusKit's local web app and problem-board API server."""
    server = ThreadingHTTPServer((host, port), CampusKitHandler)
    print(f"CampusKit Web App running at http://{host}:{port}")
    print("Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping CampusKit server...")
    finally:
        server.server_close()


# ---------------------------------------------------------------------------
# CLI Parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="campuskit",
        description="CampusKit — Cross-platform Student Skills, CLI & Offline Web Toolkit",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # problem
    prob = sub.add_parser("problem", help="Manage the Student Problem Drop Window")
    prob_sub = prob.add_subparsers(dest="prob_cmd", required=True)

    p_add = prob_sub.add_parser("add", help="Submit a new student problem")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--category", default="General")
    p_add.add_argument("--platform", default="Web + CLI")
    p_add.add_argument("--urgency", default="Medium", choices=["Low", "Medium", "High"])
    p_add.add_argument("--description", default="")
    p_add.add_argument("--author", default="CLI-User")

    p_list = prob_sub.add_parser("list", help="List submitted student problems")
    p_list.add_argument("--category", default="")

    p_exp = prob_sub.add_parser("export", help="Export a problem as GitHub Issue or Skill Prompt")
    p_exp.add_argument("id")
    p_exp.add_argument("--format", default="skill-prompt", choices=["skill-prompt", "github-issue"])

    # pdf
    pdf = sub.add_parser("pdf", help="Offline PDF creation, target-KB compression & inspection")
    pdf_sub = pdf.add_subparsers(dest="pdf_cmd", required=True)

    pdf_img = pdf_sub.add_parser("img2pdf", help="Convert images/scans to target-KB PDF")
    pdf_img.add_argument("images", nargs="+")
    pdf_img.add_argument("-o", "--output", required=True)
    pdf_img.add_argument("--max-kb", type=int, default=None)
    pdf_img.add_argument("--clean-board", action="store_true")

    pdf_md = pdf_sub.add_parser("md2pdf", help="Convert Markdown notes/lab report to PDF")
    pdf_md.add_argument("markdown")
    pdf_md.add_argument("-o", "--output", required=True)
    pdf_md.add_argument("--title", default=None)
    pdf_md.add_argument("--author", default=None)

    pdf_insp = pdf_sub.add_parser("inspect", help="Inspect PDF metadata and size")
    pdf_insp.add_argument("file")

    # cgpa
    cgpa = sub.add_parser("cgpa", help="Credit-weighted CGPA ROI & target planner")
    cgpa_sub = cgpa.add_subparsers(dest="cgpa_cmd", required=True)
    c_opt = cgpa_sub.add_parser("optimize", help="Calculate required SGPA and course leverage")
    c_opt.add_argument("--current-cgpa", type=float, required=True)
    c_opt.add_argument("--completed-credits", type=float, required=True)
    c_opt.add_argument("--target", type=float, required=True)
    c_opt.add_argument("--courses", required=True, help="e.g. 'OS:4,DBMS:4,Lab:1'")

    # viva
    viva = sub.add_parser("viva", help="Codebase-aware viva cross-question generator")
    viva_sub = viva.add_subparsers(dest="viva_cmd", required=True)
    v_scan = viva_sub.add_parser("scan", help="Scan a project directory for viva questions")
    v_scan.add_argument("path")

    # scam
    scam = sub.add_parser("scam", help="Internship description red-flag analyzer")
    scam_sub = scam.add_subparsers(dest="scam_cmd", required=True)
    s_chk = scam_sub.add_parser("check", help="Check a job description file or quoted text")
    s_chk.add_argument("input", help="Path to text file, or inline description text")

    # serve
    srv = sub.add_parser("serve", help="Run the cross-platform Web App locally")
    srv.add_argument("--host", default="127.0.0.1")
    srv.add_argument("--port", type=int, default=8765)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "problem":
        if args.prob_cmd == "add":
            entry = add_problem(
                args.title, args.category, args.platform, args.urgency, args.description, args.author
            )
            print(json.dumps(entry, indent=2, ensure_ascii=False))
            return 0
        if args.prob_cmd == "list":
            items = load_json(PROBLEMS_FILE, {"problems": []}).get("problems", [])
            if args.category:
                items = [p for p in items if p.get("category", "").lower() == args.category.lower()]
            print(json.dumps({"count": len(items), "problems": items}, indent=2, ensure_ascii=False))
            return 0
        if args.prob_cmd == "export":
            print(export_problem(args.id, args.format))
            return 0

    if args.command == "pdf":
        if args.pdf_cmd == "img2pdf":
            res = images_to_pdf(
                [Path(p) for p in args.images],
                Path(args.output),
                max_kb=args.max_kb,
                clean_board=args.clean_board,
            )
            print(json.dumps(res, indent=2))
            return 0
        if args.pdf_cmd == "md2pdf":
            res = markdown_to_pdf(Path(args.markdown), Path(args.output), args.title, args.author)
            print(json.dumps(res, indent=2))
            return 0
        if args.pdf_cmd == "inspect":
            print(json.dumps(inspect_pdf(Path(args.file)), indent=2))
            return 0

    if args.command == "cgpa" and args.cgpa_cmd == "optimize":
        courses = parse_courses_spec(args.courses)
        res = optimize_cgpa(args.current_cgpa, args.completed_credits, args.target, courses)
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "viva" and args.viva_cmd == "scan":
        print(json.dumps(scan_repo_for_viva(Path(args.path)), indent=2))
        return 0

    if args.command == "scam" and args.scam_cmd == "check":
        candidate = Path(args.input)
        text = candidate.read_text(encoding="utf-8") if candidate.exists() and candidate.is_file() else args.input
        print(json.dumps(check_internship_text(text), indent=2))
        return 0

    if args.command == "serve":
        run_server(args.host, args.port)
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
