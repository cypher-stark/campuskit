---
name: internship-shield
description: Evaluate internship or job descriptions offline against community-curated scam red flags (upfront fees, consumer HR emails, referral quotas, unpaid bonds, chat-only selection) and produce an objective risk score with evidence. Never accuses without citing exact matched signals.
---

# InternShield — Objective Red-Flag Analyzer

Helps students spot high-risk internship traps before paying fees or sharing sensitive documents.

## CLI Usage

```bash
python3 cli/campuskit.py scam check path/to/job_description.txt
```

## Rules

- Report objective **matched signals and weights** from `data/scam_signals.json` — never fabricate external verification.
- Output `LOW_RISK`, `VERIFY_CAREFULLY`, or `HIGH_RISK` alongside actionable verification steps.
