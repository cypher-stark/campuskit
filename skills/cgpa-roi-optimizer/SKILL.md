---
name: cgpa-roi-optimizer
description: Compute credit-weighted CGPA target paths and per-subject grade sensitivity (ROI) for upcoming semesters. Use when a student asks what SGPA is required to reach a placement cutoff (e.g., 8.0 CGPA) or which courses give the highest CGPA boost per grade step.
---

# CGPA-ROI Optimizer Skill

Calculates exact required SGPA and marginal CGPA gain per grade jump across credit-weighted subjects.

## CLI Usage

```bash
python3 cli/campuskit.py cgpa optimize \
  --current-cgpa 7.35 \
  --completed-credits 96 \
  --target 8.0 \
  --courses "OS:4,DBMS:4,Algorithms:4,SoftSkills:1,OSLab:2"
```

## Output

- Exact required average grade points in remaining credits (`SGPA_needed`).
- Feasibility check (`ACHIEVABLE`, `STRETCH`, or `MATHEMATICALLY_IMPOSSIBLE` if > 10.0).
- Ranked list of upcoming courses by **CGPA Impact per +1 Grade Step**, highlighting high-credit leverage subjects.
