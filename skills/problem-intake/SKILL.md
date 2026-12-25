---
name: problem-intake
description: Capture real college student problems from the first-page problem window, terminal CLI, or chat, and convert them into structured backlog entries, GitHub Issue drafts, and new Agent Skill specifications. Use when a user reports a campus workflow pain point or wants to scaffold a new CampusKit skill.
---

# Problem Intake & Skill Generator

Turns raw student pain points from the **First-Page Problem Window** or CLI into actionable engineering specs.

## Workflow

1. **Capture Problem** via Web Window (`/` top panel) or CLI:
   ```bash
   python3 cli/campuskit.py problem add \
     --title "Lab readings take hours to plot with error bars" \
     --category "Labs & Viva" \
     --platform "CLI + Web" \
     --urgency "High" \
     --description "Need CSV to error-bar plot + LaTeX table export."
   ```
2. **List / Filter Problems:**
   ```bash
   python3 cli/campuskit.py problem list --category "Labs & Viva"
   ```
3. **Export as Skill Spec / GitHub Issue:**
   ```bash
   python3 cli/campuskit.py problem export prob-101 --format skill-prompt
   ```
4. **Rule:** Never invent user complaints or fake votes; store verbatim fields in `data/problems.json`.
