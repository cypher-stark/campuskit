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
  <a href="https://github.com/cypher-stark/campuskit/issues/new"><img src="https://img.shields.io/badge/DROP%20A%20PROBLEM-0d1117?style=for-the-badge&logo=github&logoColor=ff7b29" alt="Drop a Problem"/></a>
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
      <a href="https://cypher-stark.github.io/campuskit/?tab=skills#workspace">
        <img src="./assets/architecture-bento.svg" width="100%" alt="Open CampusKit Skills &amp; CLI Hub"/>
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
