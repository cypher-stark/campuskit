# CampusKit — One Student Super-Repo (Agent Skills + Terminal CLI + Universal Web App)

> **Built for Windows, macOS, Linux & Mobile.**
> One unified open-source toolkit where students can **drop real campus problems on Page 1**, edit/compress PDFs, prepare for project vivas, optimize CGPA ROI, check internship scams, and install AI Agent Skills — all from **one repo**.

---

## Why CampusKit?

Students don't need 15 disconnected websites full of ads, paywalls, and cloud upload limits. **CampusKit** combines three interfaces over one shared toolkit:

1. **AI Agent Skills (`skills/`)** — Portable `SKILL.md` definitions compatible with Claude Code, Codex, Gemini CLI, Antigravity, and Cursor.
2. **Cross-Platform Terminal CLI (`cli/campuskit.py`)** — Zero-bloat command-line tools for Windows, macOS, Linux, and Android Termux.
3. **Offline-First Web App / PWA (`web/`)** — Responsive dark-mode studio featuring a **First-Page Student Problem Drop Window** where anyone can submit campus pain points, upvote issues, and generate ready-to-build `SKILL.md` specs or GitHub Issues.

---

## Repository Structure

```text
campuskit/
├── bin/
│   ├── campuskit             # macOS / Linux / Termux launcher
│   └── campuskit.bat         # Windows CMD / PowerShell launcher
├── cli/
│   └── campuskit.py          # Unified CLI + local web/API server
├── skills/
│   ├── pdf-studio/SKILL.md
│   ├── problem-intake/SKILL.md
│   ├── cgpa-roi-optimizer/SKILL.md
│   ├── viva-grill/SKILL.md
│   └── internship-shield/SKILL.md
├── web/
│   ├── index.html            # Cross-platform UI with First-Page Problem Window
│   ├── styles.css            # Responsive desktop + mobile dark layout
│   ├── app.js                # Zero-dependency JS PDF studio, solvers & problem board
│   ├── manifest.json         # PWA manifest
│   └── sw.js                 # Offline cache service worker
├── data/
│   ├── problems.json         # Persisted student problem submissions
│   └── scam_signals.json     # Offline internship red-flag heuristics
├── docs/
│   └── CampusKit-Blueprint.pdf
└── tests/
    └── test_campuskit.py
```

---

## Quick Start

### 1. Run the Universal Web App (Windows / Mac / Linux / Mobile)
```bash
python3 cli/campuskit.py serve --port 8765
```
Open `http://127.0.0.1:8765` (or open `web/index.html` directly in any browser — it works offline even without the server!).

### 2. Use Terminal CLI Anywhere
```bash
# Submit a student problem from terminal
./bin/campuskit problem add --title "75% attendance medical rule parser" --category Academics --platform CLI

# Compress images / whiteboard scans into a PDF under 250 KB
./bin/campuskit pdf img2pdf notes1.jpg notes2.jpg -o submission.pdf --max-kb 250 --clean-board

# Convert Markdown lab report to formatted PDF
./bin/campuskit pdf md2pdf report.md -o lab_report.pdf --title "OS Lab 4" --author "Roll 21045"

# Scan a project repo for Viva cross-questions
./bin/campuskit viva scan ./my-project

# Optimize remaining semester grades for target CGPA
./bin/campuskit cgpa optimize --current-cgpa 7.4 --completed-credits 96 --target 8.0 --courses "OS:4,DBMS:4,CN:3,Lab:1"

# Check internship description for scam red flags
./bin/campuskit scam check jd.txt
```

### 3. Install as AI Agent Skills
Copy or link any folder from `skills/` into your `.agents/skills/` or `~/.agents/skills/` directory so your AI coding assistant automatically learns CampusKit workflows.
