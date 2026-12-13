#!/usr/bin/env python3.10
"""Verify subagent research records and compile the master CSV.

Mechanical checks (per grounded-citations skill):
  - structure: all required fields, valid enums, degrees 0-3
  - quotes: <=25 words, https-only, no huggingface.co / local URLs
  - provenance: every quote must appear verbatim (whitespace-collapsed,
    then alphanumeric-normalized fallback) in a saved extract file
  - no duplicate botanical names across the two files

Then writes data/botanicals.csv for src/plot_chart.py.
"""
import csv
import glob
import json
import os
import re
from collections import Counter

R = "/home/walker/projects/botanical-energetics/research"
OUT = "/home/walker/projects/botanical-energetics/data/botanicals.csv"

REQUIRED = ["common_name", "latin", "origin", "temperature", "temperature_degree",
            "moisture", "moisture_degree", "confidence", "quotes"]
BAD_URL = re.compile(r"(localhost|127\.0\.0\.1|192\.168\.|10\.0\.|file://)")


def collapse(s):
    return re.sub(r"\s+", " ", s).strip()


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load_extracts(sub):
    texts = {}
    for p in glob.glob(os.path.join(R, sub, "*.txt")):
        with open(p, encoding="utf-8", errors="replace") as f:
            texts[os.path.basename(p)] = collapse(f.read())
    return texts


def main():
    problems, records, seen = [], [], {}
    for fname, want, ext_dir in [("old_world.json", "old_world", "extracts_old"),
                                 ("new_world.json", "new_world", "extracts_new")]:
        with open(os.path.join(R, fname)) as f:
            recs = json.load(f)
        ext = load_extracts(os.path.join(R, ext_dir))
        print(f"{fname}: {len(recs)} records, {len(ext)} extracts")
        for i, r in enumerate(recs):
            rid = f"{fname}[{i}:{r.get('common_name', '?')}]"
            for k in REQUIRED:
                if k not in r:
                    problems.append(f"{rid} missing {k}")
            if r.get("origin") != want:
                problems.append(f"{rid} origin={r.get('origin')}")
            if r.get("temperature") not in ("warming", "cooling", "neutral"):
                problems.append(f"{rid} temperature={r.get('temperature')}")
            if r.get("moisture") not in ("drying", "moistening", "neutral"):
                problems.append(f"{rid} moisture={r.get('moisture')}")
            for k in ("temperature_degree", "moisture_degree"):
                v = r.get(k)
                if not (isinstance(v, int) and 0 <= v <= 3):
                    problems.append(f"{rid} {k}={v}")
            if r.get("confidence") not in ("documented", "inferred"):
                problems.append(f"{rid} confidence={r.get('confidence')}")
            claims = {q.get("claim") for q in r.get("quotes", [])}
            for c in ("temperature", "moisture", "origin"):
                if c not in claims:
                    problems.append(f"{rid} no {c} quote")
            for q in r.get("quotes", []):
                t = q.get("text", "")
                if len(t.split()) > 25:
                    problems.append(f"{rid} quote >25w: {t[:50]!r}")
                u = q.get("url", "")
                if not u.startswith("https://"):
                    problems.append(f"{rid} non-https {u}")
                if "huggingface.co" in u or BAD_URL.search(u):
                    problems.append(f"{rid} bad url {u}")
                ct = collapse(t)
                hit = any(ct in v for v in ext.values())
                if not hit:
                    hit = any(norm(t) in norm(v) for v in ext.values())
                if not hit:
                    problems.append(f"{rid} quote NOT in extracts: {t[:70]!r}")
            nm = r.get("common_name", "").lower()
            if nm in seen:
                problems.append(f"{rid} duplicate name vs {seen[nm]}")
            seen[nm] = fname
            r["_file"] = want
            records.append(r)

    print(f"\nTOTAL {len(records)} records | problems: {len(problems)}")
    for p in problems:
        print("PROBLEM:", p)

    q = Counter((r["temperature"], r["moisture"]) for r in records)
    print("\nquadrants:", dict(q))
    print("confidence:", dict(Counter(r["confidence"] for r in records)),
          "| origins:", dict(Counter(r["origin"] for r in records)))

    if problems:
        print("\nREFUSING to compile CSV until problems are fixed")
        return 1

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["common_name", "latin", "origin", "temperature", "temperature_degree",
                    "moisture", "moisture_degree", "origin_note", "confidence", "notes", "sources"])
        for r in sorted(records, key=lambda r: (r["_file"], r["common_name"].lower())):
            notes = " | ".join(x for x in (r.get("temperature_note", "").strip(),
                                          r.get("moisture_note", "").strip()) if x)
            urls = []
            for qd in r.get("quotes", []):
                u = qd.get("url", "")
                if u and u not in urls:
                    urls.append(u)
            w.writerow([r["common_name"], r["latin"], r["origin"], r["temperature"],
                        r["temperature_degree"], r["moisture"], r["moisture_degree"],
                        r.get("origin_note", ""), r["confidence"], notes, "; ".join(urls)])
    print(f"\nwrote {OUT} ({len(records)} rows)")

    # compact deliverable list for chat
    print("\n=== DELIVERABLE LIST ===")
    for origin, label in [("old_world", "OLD WORLD"), ("new_world", "NEW WORLD")]:
        print(f"--- {label} ---")
        for r in sorted((x for x in records if x["origin"] == origin),
                        key=lambda r: r["common_name"].lower()):
            deg = ""
            if r["confidence"] == "inferred":
                deg = " *"
            print(f"{r['common_name']} ({r['latin']}) — {r['temperature']}, "
                  f"{r['moisture']}{deg}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
