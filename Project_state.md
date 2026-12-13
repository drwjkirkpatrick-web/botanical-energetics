# Project State: Botanical Energetics Chart

> **Last updated:** 2026-12-13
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
- [x] Project scaffolded; skills loaded (project-state-management, clinical-reference-databases, grounded-citations, remedy_personality_picker)
- [x] Environment verified: /usr/bin/python3.10, matplotlib 3.5.1, git 2.34.1

### In Progress
- [ ] Old world research (subagent sa-0-1985afc0) → research/old_world.json
- [ ] New world research (subagent sa-1-5f603c9a) → research/new_world.json

### Not Started
- [ ] Verify subagent records (structure + quote substring checks against saved extracts)
- [ ] Compile master dataset data/botanicals.csv
- [ ] Chart script src/plot_chart.py → output/botanical_energetics_chart.png
- [ ] README.md (Phosphorus personality)
- [ ] git commit (Walker pushes to origin main)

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
> **Next:** Compile data/botanicals.csv once both research subagents return and records verify.

## 6. Environment & Tooling Notes
- Runtime: /usr/bin/python3.10; matplotlib 3.5.1; git 2.34.1
- Skills: project-state-management, grounded-citations, clinical-reference-databases, remedy_personality_picker (Phosphorus for README)
- Subagent transcripts: ~/.hermes/cache/delegation/live/deleg_3ff3cfa5/task-{0,1}.log
- GitHub: drwjkirkpatrick-web, branch main; Walker pushes after commits

## 7. Recent Session Log
- 2026-12-13: Project created; scaffolded; research dispatched to 2 parallel subagents.
- 2026-12-13: Chart script verified (synthetic CSV + vision QC; 4 layout bugs fixed); subagents mid-research, 168 source extracts saved.

## 8. References
- Skill: research/grounded-citations (quote-provenance rules for subagent records)
- Local DB cross-check: ~/.hermes/projects/botanical_repertory/data/botanical.sqlite
