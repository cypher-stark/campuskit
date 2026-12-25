<div align="center">

<a href="https://cypher-stark.github.io/campuskit/">
  <img src="./assets/campuskit-banner.svg" width="900" alt="CampusKit — Agent Skills, Terminal CLI &amp; Offline Web App"/>
</a>

<br/>

<p>
  <a href="https://cypher-stark.github.io/campuskit/"><img src="https://img.shields.io/badge/LIVE%20WEB%20APP-0d1117?style=for-the-badge&logo=googlechrome&logoColor=ff7b29" alt="Live Web App"/></a>
  <a href="https://cypher-stark.github.io/campuskit/#problem-window"><img src="https://img.shields.io/badge/PROBLEM%20WINDOW-ff7b29?style=for-the-badge&logo=target&logoColor=0d1117" alt="First-Page Problem Window"/></a>
  <a href="https://cypher-stark.github.io/campuskit/CampusKit-Blueprint.pdf"><img src="https://img.shields.io/badge/BLUEPRINT%20PDF-0d1117?style=for-the-badge&logo=adobeacrobatreader&logoColor=38bdf8" alt="Blueprint PDF"/></a>
  <a href="https://cypher-stark.github.io/campuskit/CampusKit-Audit-ProsCons-Report.pdf"><img src="https://img.shields.io/badge/AUDIT%20REPORT%20PDF-0d1117?style=for-the-badge&logo=files&logoColor=a78bfa" alt="Audit Report PDF"/></a>
  <a href="https://github.com/cypher-stark/campuskit/actions/workflows/ci.yml"><img src="https://img.shields.io/badge/WIN%20·%20MAC%20·%20LINUX%20·%20MOBILE-0d1117?style=for-the-badge&logo=githubactions&logoColor=4ade80" alt="Cross-Platform CI"/></a>
  <a href="#how-campuskit-works-step-by-step"><img src="https://img.shields.io/badge/HOW%20IT%20WORKS-0d1117?style=for-the-badge&logo=readthedocs&logoColor=38bdf8" alt="Step-by-Step Guide"/></a>
</p>

<br/>

<!-- Bento Row: First-Page Problem Window HUD + Unified Architecture -->
<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://cypher-stark.github.io/campuskit/#problem-window">
        <img src="./assets/problem-window-hud.svg" width="100%" alt="Open First-Page Campus Problem Drop Window"/>
      </a>
    </td>
    <td width="50%" valign="top">
      <a href="#how-campuskit-works-step-by-step">
        <img src="./assets/architecture-bento.svg" width="100%" alt="CampusKit Architecture — 1 Engine, 3 Surfaces, 4 Platforms"/>
      </a>
    </td>
  </tr>
</table>

<img src="./assets/divider.svg" width="900" alt="Divider"/>

</div>

### Why CampusKit?

Stop wasting time on ad-filled websites, paywalled PDF compressors, and dead GitHub clone repos. **CampusKit** packs an entire student toolkit into **one zero-cloud repo** with three synchronized interfaces:

1. **[First-Page Problem Drop Window](https://cypher-stark.github.io/campuskit/#problem-window)** — Students post real campus bottlenecks right on Page 1, upvote priorities, and export 1-click **`SKILL.md` prompts** or **GitHub Issues**.
2. **[Offline-First Web App / PWA](https://cypher-stark.github.io/campuskit/)** — Runs directly at **[cypher-stark.github.io/campuskit](https://cypher-stark.github.io/campuskit/)** on **Windows, macOS, Linux, Android & iOS**.
3. **Terminal CLI + AI Agent Skills** — Native launchers ([`./bin/campuskit`](./bin/campuskit) & [`bin\campuskit.bat`](./bin/campuskit.bat)) plus portable [`skills/*/SKILL.md`](./skills/) files for Claude Code, Codex, Gemini CLI & Cursor.

<br/>

## How CampusKit Works (Step-by-Step)

<div align="center">
  <a href="https://cypher-stark.github.io/campuskit/">
    <img src="./assets/step-by-step-flow.svg" width="920" alt="How CampusKit Works — 4-Step Pipeline"/>
  </a>
</div>

<br/>

```mermaid
flowchart LR
  U["Student Input (Phone / Browser / CLI / Agent)"] --> S{"Choose Surface"}
  S -->|"GitHub Pages / Offline PWA"| W["web/app.js + web/sw.js (campuskit-v3)"]
  S -->|"Terminal Launcher"| C["cli/campuskit.py (Win / macOS / Linux)"]
  S -->|"AI Coding Agent"| K["skills/*/SKILL.md"]
  W & C --> M["On-Device Local Engines (Zero Cloud Upload)"]
  M --> P1["PDF Studio: Board Clean + Binary-Search &lt;250KB"]
  M --> P2["VivaGrill: Repo Walk (Skip node_modules) -&gt; Questions"]
  M --> P3["CGPA-ROI: Credit-Weighted SGPA + Leverage Rank"]
  M --> P4["InternShield: Offline Scam Pattern Scoring"]
  M --> P5["Problem Drop: localStorage / atomic data/problems.json"]
```

### Step-by-Step Walkthrough by Module

1. **Step 1 — Deep-Link Routing & Offline Boot ([`web/index.html`](./web/index.html), [`web/app.js`](./web/app.js), [`web/sw.js`](./web/sw.js))**
   - When you open `https://cypher-stark.github.io/campuskit/?tab=pdf#workspace` (or serve locally on port `8765`), `syncTabFromUrl()` reads `?tab=` or `#tab-` and switches straight to the requested tool without page reloads.
   - `web/sw.js` (`campuskit-v3`) caches the UI shell, [`CampusKit-Blueprint.pdf`](https://cypher-stark.github.io/campuskit/CampusKit-Blueprint.pdf), and [`CampusKit-Audit-ProsCons-Report.pdf`](https://cypher-stark.github.io/campuskit/CampusKit-Audit-ProsCons-Report.pdf), matching `?tab=` routes offline via `ignoreSearch: true`.

2. **Step 2 — First-Page Problem Drop Window ([`cli/campuskit.py`](./cli/campuskit.py), [`data/problems.json`](./data/problems.json))**
   - Submitting the Page-1 form writes locally to `localStorage` (`campuskit_problems_v1`) when hosted statically on GitHub Pages, or sends `POST /api/problems` when running `./bin/campuskit serve` locally.
   - In local server / CLI mode, `add_problem()` acquires `_DATA_LOCK`, assigns `prob-1xx`, and persists atomically via `save_json()` (`.tmp` write + `os.replace`) to `data/problems.json`.
   - Clicking **Build Skill** or **Open on GitHub Issues** formats the entry (`export_problem`) into a ready-to-paste `SKILL.md` prompt or pre-filled GitHub issue URL.

3. **Step 3 — Local PDF Studio `<250KB` ([`cli/campuskit.py`](./cli/campuskit.py), [`web/app.js`](./web/app.js))**
   - **Whiteboard Cleaning (`--clean-board`):** Grayscale + adaptive luminance contrast removes phone camera shadows before compression.
   - **Target-KB Binary Search (`--max-kb 250`):** Repeatedly encodes JPEG frames at binary-searched quality and max dimensions until final byte size fits strictly below your portal's KB limit.
   - **Pure PDF Assembly & Inspection:** `_build_minimal_jpeg_pdf()` packs `/DCTDecode` JPEG streams into a standard `PDF 1.4` file with zero external upload; `inspect_pdf()` checks byte size, page count, `/Encrypt`, and `/ObjStm` flags locally.

4. **Step 4 — VivaGrill Codebase Examiner ([`skills/viva-grill/SKILL.md`](./skills/viva-grill/SKILL.md))**
   - Walks your project directory while skipping `IGNORE_DIRS` (`.git`, `node_modules`, `.venv`, `build`, `dist`, `target`, `.next`).
   - Inspects routes, SQL queries, dependency manifests (`package.json`, `requirements.txt`), and comment `TODO|FIXME` markers to generate targeted external-viva cross-questions tied to your actual code.

5. **Step 5 — CGPA-ROI Optimizer & InternShield ([`data/scam_signals.json`](./data/scam_signals.json))**
   - **CGPA-ROI:** Parses `Course:Credits`, computes required semester SGPA across completed credits to hit target CGPA, and ranks subjects by CGPA leverage per `+1` grade jump.
   - **InternShield:** Matches offer text offline against weighted rules in `SCAM_RULES` & `data/scam_signals.json` (upfront registration/kit fees, free HR email domains, WhatsApp/Telegram-only hiring, unpaid bond traps).

<br/>

### Core Modules Inside Version 1.0

<table width="100%">
  <tr>
    <td width="33%" valign="top">
      <br/>
      <sub><b>01 &nbsp;·&nbsp; FIRST PAGE</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/#problem-window">Problem Drop Window</a></h3>
      Submit campus pain points, search &amp; upvote issues, and generate instant AI Skill prompts or pre-filled GitHub Issues.
      <br/><br/>
      <sub><code>Web UI</code> &nbsp; <code>CLI</code> &nbsp; <code>problem-intake</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/#problem-window">Open Window →</a> · <a href="./skills/problem-intake/SKILL.md">Skill</a> · <a href="https://github.com/cypher-stark/campuskit/issues/new">Issue</a>
      <br/><br/>
    </td>
    <td width="33%" valign="top">
      <br/>
      <sub><b>02 &nbsp;·&nbsp; ZERO UPLOAD</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/?tab=pdf#workspace">Local PDF Studio</a></h3>
      Whiteboard shadow-cleaner + binary-search target-KB compressor (e.g. strictly <code>&lt;250KB</code>), Markdown lab PDFs &amp; inspector.
      <br/><br/>
      <sub><code>Pure JS</code> &nbsp; <code>Pillow</code> &nbsp; <code>pdf-studio</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/?tab=pdf#workspace">Open Studio →</a> · <a href="./skills/pdf-studio/SKILL.md">Skill</a>
      <br/><br/>
    </td>
    <td width="34%" valign="top">
      <br/>
      <sub><b>03 &nbsp;·&nbsp; CODEBASE EXAM</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/?tab=viva#workspace">VivaGrill Scanner</a></h3>
      Scans your actual project folder (manifests, SQL, auth, routes, TODOs) to generate brutal project-specific viva cross-questions.
      <br/><br/>
      <sub><code>AST/Regex</code> &nbsp; <code>CLI/Web</code> &nbsp; <code>viva-grill</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/?tab=viva#workspace">Scan Repo →</a> · <a href="./skills/viva-grill/SKILL.md">Skill</a>
      <br/><br/>
    </td>
  </tr>
  <tr>
    <td width="33%" valign="top">
      <br/>
      <sub><b>04 &nbsp;·&nbsp; PLACEMENT PREP</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/?tab=cgpa#workspace">CGPA-ROI Optimizer</a></h3>
      Calculates exact required SGPA and ranks upcoming courses by CGPA leverage per <code>+1</code> grade jump.
      <br/><br/>
      <sub><code>Solver</code> &nbsp; <code>CLI/Web</code> &nbsp; <code>cgpa-roi-optimizer</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/?tab=cgpa#workspace">Optimize →</a> · <a href="./skills/cgpa-roi-optimizer/SKILL.md">Skill</a>
      <br/><br/>
    </td>
    <td width="33%" valign="top">
      <br/>
      <sub><b>05 &nbsp;·&nbsp; SCAM DEFENSE</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/?tab=scam#workspace">InternShield</a></h3>
      Flags registration fee traps, consumer HR emails, referral quotas &amp; unpaid bonds offline before you apply.
      <br/><br/>
      <sub><code>Heuristics</code> &nbsp; <code>CLI/Web</code> &nbsp; <code>internship-shield</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/?tab=scam#workspace">Check Offer →</a> · <a href="./skills/internship-shield/SKILL.md">Skill</a>
      <br/><br/>
    </td>
    <td width="34%" valign="top">
      <br/>
      <sub><b>06 &nbsp;·&nbsp; DOCUMENTATION</b></sub><br/>
      <h3><a href="https://cypher-stark.github.io/campuskit/CampusKit-Blueprint.pdf">Documentation &amp; Audit</a></h3>
      4-page architectural Blueprint PDF + 3-page Engineering Audit &amp; Pros/Cons Report PDF.
      <br/><br/>
      <sub><code>Architecture</code> &nbsp; <code>Security Audit</code></sub><br/><br/>
      <a href="https://cypher-stark.github.io/campuskit/CampusKit-Blueprint.pdf">Blueprint PDF →</a> · <a href="https://cypher-stark.github.io/campuskit/CampusKit-Audit-ProsCons-Report.pdf">Audit Report →</a>
      <br/><br/>
    </td>
  </tr>
</table>

<br/>

### Quick Start — Run Everywhere

```bash
# 1. Clone & launch the Web App + First-Page Problem Window locally
git clone https://github.com/cypher-stark/campuskit.git
cd campuskit
./bin/campuskit serve --port 8765       # Windows: bin\campuskit.bat serve --port 8765
```

```bash
# 2. Run any tool straight from Terminal
./bin/campuskit problem add --title "Hostel Wi-Fi cap" --urgency High
./bin/campuskit pdf img2pdf notes1.jpg notes2.jpg -o submit.pdf --max-kb 250 --clean-board
./bin/campuskit pdf md2pdf report.md -o lab.pdf --title "OS Lab 4" --author "Roll 21045"
./bin/campuskit cgpa optimize --current-cgpa 7.4 --completed-credits 96 --target 7.85 --courses "OS:4,DBMS:4,Lab:1"
./bin/campuskit viva scan ./my-project
./bin/campuskit scam check job_description.txt
```

<details>
<summary><sub><b>⌘ &nbsp;INSTALLABLE AI AGENT SKILLS (skills/*/SKILL.md)</b></sub></summary>

<br/>

| Skill | Path | Live Tool | Purpose |
| :--- | :--- | :--- | :--- |
| `pdf-studio` | [`skills/pdf-studio/SKILL.md`](./skills/pdf-studio/SKILL.md) | [PDF Studio →](https://cypher-stark.github.io/campuskit/?tab=pdf#workspace) | Target-KB scan PDFs, lab reports & local PDF inspector |
| `problem-intake` | [`skills/problem-intake/SKILL.md`](./skills/problem-intake/SKILL.md) | [Problem Window →](https://cypher-stark.github.io/campuskit/#problem-window) | Capture campus problems & generate skill specs |
| `cgpa-roi-optimizer` | [`skills/cgpa-roi-optimizer/SKILL.md`](./skills/cgpa-roi-optimizer/SKILL.md) | [CGPA-ROI →](https://cypher-stark.github.io/campuskit/?tab=cgpa#workspace) | Credit-weighted SGPA & course leverage solver |
| `viva-grill` | [`skills/viva-grill/SKILL.md`](./skills/viva-grill/SKILL.md) | [VivaGrill →](https://cypher-stark.github.io/campuskit/?tab=viva#workspace) | Repo-grounded viva cross-question generator |
| `internship-shield` | [`skills/internship-shield/SKILL.md`](./skills/internship-shield/SKILL.md) | [InternShield →](https://cypher-stark.github.io/campuskit/?tab=scam#workspace) | Offline internship red-flag analyzer |

</details>

<div align="center">

<img src="./assets/divider.svg" width="900" alt="Divider"/>

<sub><b>CAMPUSKIT</b> &nbsp;·&nbsp; Built by <a href="https://github.com/cypher-stark">StarrK (Mallikarjuna Verma)</a> &nbsp;·&nbsp; <a href="https://cypher-stark.github.io/campuskit/">Live Web App</a> &nbsp;·&nbsp; <a href="https://cypher-stark.github.io/campuskit/#problem-window">Problem Window</a> &nbsp;·&nbsp; <a href="https://cypher-stark.github.io/campuskit/CampusKit-Blueprint.pdf">Blueprint PDF</a> &nbsp;·&nbsp; <a href="https://github.com/cypher-stark/campuskit/issues/new">Issues</a></sub>

</div>
