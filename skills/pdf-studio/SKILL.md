---
name: pdf-studio
description: Create, clean, compress to an exact KB target, and inspect student PDFs offline via CampusKit CLI or the cross-platform web app. Use when converting whiteboard/handwritten scan photos into clean PDFs under strict portal KB limits (e.g. <250 KB), formatting Markdown lab reports, or inspecting PDF structure without uploading private files to third-party servers.
---

# PDF Studio Skill

Turn student notes, whiteboard photos, and Markdown lab reports into clean, portal-ready PDFs locally across Windows, macOS, Linux, and Mobile browsers.

## Capabilities

1. **Images / Whiteboard Scans -> Target-KB PDF (`img2pdf`)**
   - Applies high-contrast board cleanup (grayscale + adaptive stretch) when `--clean-board` is passed.
   - Binary-searches JPEG quality/scaling to guarantee output size stays under `--max-kb` (e.g., `250 KB` for university portals).
2. **Markdown Lab Report -> Styled Academic PDF (`md2pdf`)**
   - Generates clean cover metadata (Title, Author/Roll No, Course), headings, bullet lists, and code blocks.
3. **PDF Structure Inspector (`inspect`)**
   - Checks file size, page count, PDF version, and compression status locally without third-party uploads.

## CLI Usage

```bash
# Convert scanned pages to a clean PDF strictly under 250 KB
python3 cli/campuskit.py pdf img2pdf page1.jpg page2.jpg -o assignment.pdf --max-kb 250 --clean-board

# Convert a Markdown lab report to formatted PDF
python3 cli/campuskit.py pdf md2pdf report.md -o lab4.pdf --title "OS Scheduling Lab" --author "Roll 21045"

# Inspect PDF size and structure
python3 cli/campuskit.py pdf inspect assignment.pdf
```

## Web App Mode

Open the **PDF Studio** tab in the CampusKit Web App (`python3 cli/campuskit.py serve`) for 100% client-side mobile/desktop PDF creation with zero file upload.
