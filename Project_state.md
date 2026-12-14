# Project State: Botanical Energetics Chart

> **Last updated:** 2026-12-14
> **Current phase:** build
> **Overall health:** green

---

## 1. Goal (1–2 sentences)
Research the traditional energetics (warming–cooling, moistening–drying) of old
and new world botanical medicines from online materia medicas, and plot them on
a chart: vertical axis = warming (top) → cooling (bottom); horizontal axis =
moistening (left) → drying (right).

## 2. Current Status
### Done
- [x] Research: 71 records (42 old world / 29 new world), 313 source extracts, 280+ verbatim quotes
- [x] Mechanical verification: 0 problems (quote substrings, structure, URL policy, dupes)
- [x] data/botanicals.csv compiled (71 rows)
- [x] Chart rendered + vision QC passed (71 labels legible, leader lines, round 2)
- [x] README.md (Phosphorus voice)
- [x] GitHub repo created + pushed: drwjkirkpatrick-web/botanical-energetics (public, main)
- [x] Medicinal culinary botanicals added: onion, damasc rose, celery, turmeric, cardamom, coriander, cumin, fennel, mustard, nutmeg, parsley, saffron, dill, star anise (old world); cocoa, vanilla, allspice, papaya (new world)
- [x] Grounded-citations ledger populated with all cited URLs

### In Progress
- [ ] (none)

### Not Started
- [ ] (optional) interactive HTML version of the chart

## 3. Architecture & Key Decisions
| Decision | Rationale | Date |
|---|---|---|
| Old world = native to Europe/Asia/Africa pre-1492; new world = native to the Americas | Standard botanical-geography split | 2026-12-13 |
| Data-driven: research JSON → data/botanicals.csv → chart | CSV is editable by Walker; chart regenerates from data | 2026-12-13 |
| Degrees on 0–3 scale (mild/moderate/strong; 0 = neutral) | Materia medicas differ in intensity language; degree preserves it | 2026-12-13 |
| Each record carries verbatim-quote provenance (grounded-citations) | Verifiable, not hallucinated | 2026-12-13 |
| Chart axes: vertical warming→cooling, horizontal moistening→drying; quadrant tints; old/new world color-coded | As requested | 2026-12-13 |

## 4. Blockers & Risks
- **Risk:** Energetics conflicts between materia medicas → record both readings, majority pick, confidence=inferred.
- **Risk:** Warm-moist quadrant may be thin (esp. new world) → report honestly, don't force.

## 5. Next Step (only ONE)
> **Next:** Push updated 71-botanical chart to origin main.

## 6. Environment & Tooling Notes
- Runtime: /usr/bin/python3.10; matplotlib 3.5.1; git 2.34.1
- Skills: project-state-management, grounded-citations, clinical-reference-databases, remedy_personality_picker (Phosphorus for README), botanical-energetics
- Subagent transcripts: ~/.hermes/cache/delegation/live/deleg_bcaa1852/task-{0-5}.log, deleg_b2cc241b/task-{0-5}.log, deleg_e2bfec99/task-{0-3}.log, deleg_d8f31b22/task-{0-1}.log
- GitHub: drwjkirkpatrick-web, branch main; Walker pushes after commits
- Grounded-citations ledger: ~/.hermes/cache/citations/botanical_additions_ledger.json

## 7. Recent Session Log
- 2026-12-13: Project created; scaffolded; research dispatched to 2 parallel subagents.
- 2026-12-13: Chart script verified (synthetic CSV + vision QC; 4 layout bugs fixed); subagents mid-research, 168 source extracts saved.
- 2026-12-13: Research returned (53 records, 0 verification problems); CSV compiled; chart QC-passed round 2 (leader lines); README written.
- 2026-12-13: gh token re-authorized via device flow; repo created and pushed to drwjkirkpatrick-web/botanical-energetics (public, main @ f56e1e7).
- 2026-12-14: Searched global-recipe-db ingredient lists for culinary botanicals with clinical use in botanical medicine; dispatched subagents to research 18 additions (14 old world, 4 new world).
- 2026-12-14: Merged 18 new records with verbatim quotes + extracts; verify_and_compile.py passed (71 rows, 0 problems); chart regenerated and vision QC passed.
- 2026-12-14: Populated grounded-citations ledger with 105 source URLs for the new botanical records.

## 8. References
- Skill: research/grounded-citations (quote-provenance rules for subagent records)
- Local DB cross-check: ~/.hermes/projects/botanical_repertory/data/botanical.sqlite
