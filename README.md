# Botanical Energetics Chart 🌿

*53 botanical medicines — one map of warming & cooling, moistening & drying.*

![Botanical Energetics Chart](output/botanical_energetics_chart.png)

## The Idea

Every great herbal tradition — Greek humoral medicine, Ayurveda, Chinese
medicine, Physiomedicalism — describes plants along two axes:

- **Temperature**: warming ↔ cooling
- **Moisture**: moistening ↔ drying

This project gathers 53 botanicals from both sides of the Atlantic —
**old world** (native to Europe, Asia, Africa) and **new world** (native to
the Americas) — and places them all on one chart.

## Reading the Chart

- **Vertical**: warming (top) → cooling (bottom)
- **Horizontal**: moistening (left) → drying (right)
- **Green circles** = old world · **Red triangles** = new world
- **Hollow markers** = inferred from conflicting or translated sources
- Scale: 0 = neutral · 1 = mild · 2 = moderate · 3 = strong

## What the Map Reveals

- **The warm-moist corner is the rarest** (6 of 53): the deep, unctuous,
  nourishing tonics — Asian ginseng, astragalus, ashwagandha, fenugreek,
  dong quai. The new world contributes exactly one: saw palmetto.
- **The ginseng mirror**: Asian ginseng (warming, moistening) sits opposite
  American ginseng (cooling, moistening) — the classic East/West constitutional
  contrast, visible in a single glance.
- **Kitchen spices live top-right** (warm & dry): ginger, cinnamon, thyme,
  rosemary, black pepper, clove — and cayenne, the new world's hottest
  contribution to the old world's spice rack.
- **Bitter alteratives live bottom-right** (cool & dry): dandelion, burdock,
  echinacea, goldenseal, Oregon grape — the detoxifying band on both continents.

## Data & Provenance

Every classification is grounded in a cited source. No from-memory entries.

| File | What it holds |
|---|---|
| `research/old_world.json` | 28 records, each with verbatim quotes + URLs |
| `research/new_world.json` | 25 records, each with verbatim quotes + URLs |
| `data/botanicals.csv` | The compiled chart dataset (edit this to adjust) |
| `src/verify_and_compile.py` | Mechanical verifier — gates the CSV |
| `src/plot_chart.py` | Renders the chart from the CSV |

Every claim in the research records carries a verbatim quote (≤25 words)
sliced from a fetched page, and every quote is mechanically substring-checked
against the saved page text before the CSV is allowed to compile.

**Sources include**: Rosalee de la Forêt (LearningHerbs), Sacred Lotus TCM
database, Banyan Botanicals, Culpeper's Complete Herbal, Henriette's Herbal
(Cook, King's, Felter, Ellingwood), Jim McDonald, Herbal Reality, Christopher
Hobbs, Mountain Rose Herbs, youarethehealer, Wikipedia (native ranges), and
more — 192 fetched source pages in total, preserved as extracts.

## Honest Conflicts

15 of 53 entries are **hollow** — materia medicas genuinely disagree on them:

- **Chamomile**: warm (Culpeper, modern herbalists) vs cool (TCM-adjacent
  readings) — resolved warming/drying by majority
- **Milk thistle**: three readings (neutral, warm, cool)
- **Pleurisy root**: re-read from the expected warm/dry to **cooling &
  moistening** (Felter: "By softening and moistening the skin, temperature is
  safely reduced")
- **Saw palmetto**: warm/moistening per Sinadinos vs cool/dry tags — the
  majority reading wins a rare spot in the nearly-empty warm-moist quadrant

Both readings live in the research records with their quotes.

## Regenerate

```bash
python3.10 src/verify_and_compile.py   # re-verify research + rebuild CSV
python3.10 src/plot_chart.py           # re-render the chart
```

Hand-edit `data/botanicals.csv` (or the research JSONs), re-run, done.

## A Note on Use

For herbalists, students, and practitioners of botanical medicine — an
educational synthesis of traditional energetics, not medical advice. Sources
are traditional and modern materia medicas; your clinical judgment comes first.
