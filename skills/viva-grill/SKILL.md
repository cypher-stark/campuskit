---
name: viva-grill
description: Scan any student project directory locally and generate adversarial viva/interview cross-questions grounded in the actual manifests, routes, database models, and code patterns found in that repository. Use before minor/major project vivas or placement technical rounds.
---

# VivaGrill — Codebase-Aware Examiner Skill

Avoids generic textbook questions by inspecting the student's actual project stack and architecture.

## CLI Usage

```bash
python3 cli/campuskit.py viva scan /path/to/student-project
```

## What It Inspects Locally

1. Dependency manifests (`package.json`, `requirements.txt`, `pyproject.toml`, `Cargo.toml`, `go.mod`, `pom.xml`).
2. Source file counts, languages, SQL/schema definitions, API endpoints, auth/crypto usage, and `TODO`/`FIXME` markers.
3. Emits targeted cross-questions grouped into:
   - **Architecture & Tradeoffs** (e.g., why SQLite/Mongo/Express/FastAPI)
   - **Concurrency, Edge Cases & Security** (input validation, auth, timeouts)
   - **Code-Specific Traps** (referencing actual files/endpoints discovered)
