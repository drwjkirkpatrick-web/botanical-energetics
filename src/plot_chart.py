#!/usr/bin/env python3.10
"""Plot botanical medicines on a traditional-energetics chart.

Reads data/botanicals.csv and writes output/botanical_energetics_chart.png.

Axes (as specified by Walker):
  vertical   : warming (top, +3) -> cooling (bottom, -3)
  horizontal : moistening (left, -3) -> drying (right, +3)

CSV columns:
  common_name, latin, origin, temperature, temperature_degree,
  moisture, moisture_degree, origin_note, confidence, notes

  origin     : old_world | new_world
  temperature: warming | cooling | neutral      (degree 0-3)
  moisture   : moistening | drying | neutral     (degree 0-3)
  confidence : documented | inferred             (inferred = hollow marker)

Usage:
  python3.10 src/plot_chart.py [--csv PATH] [--out PATH]
"""
import argparse
import csv
import math
import sys
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.transforms import Bbox

PROJECT = "/home/walker/projects/botanical-energetics"

TEMP_MAP = {"warming": 1, "cooling": -1, "neutral": 0}
MOIST_MAP = {"drying": 1, "moistening": -1, "neutral": 0}

ORIGIN_COLOR = {"old_world": "#00695c", "new_world": "#bf360c"}
ORIGIN_LABEL = {
    "old_world": "Old world (Europe/Asia/Africa)",
    "new_world": "New world (Americas)",
}

# (x0, y0, w, h, tint, corner label)
QUADRANTS = [
    (-3.6, 0.0, 3.6, 3.6, "#c8e6c9", "warming & moistening"),
    (0.0, 0.0, 3.6, 3.6, "#ffe0b2", "warming & drying"),
    (-3.6, -3.6, 3.6, 3.6, "#bbdefb", "cooling & moistening"),
    (0.0, -3.6, 3.6, 3.6, "#e6d9ec", "cooling & drying"),
]

OFFSET_CANDIDATES = [
    (6, 5), (-6, 5), (6, -5), (-6, -5),
    (0, 7), (0, -7), (9, 0), (-9, 0),
    (11, 9), (-11, 9), (11, -9), (-11, -9),
    (15, 12), (-15, 12), (15, -12), (-15, -12),
    (0, 17), (0, -17), (19, 0), (-19, 0),
    (21, 18), (-21, 18), (21, -18), (-21, -18),
    (27, 24), (-27, 24), (27, -24), (-27, -24),
    (33, 30), (-33, 30), (33, -30), (-33, -30),
    (40, 7), (-40, 7), (40, -7), (-40, -7),
    (48, 12), (-48, 12), (48, -12), (-48, -12),
]

LEADER_DISTANCE_THRESHOLD = 22


def load_rows(path):
    """Load and validate CSV rows; returns list of dicts with x/y coordinates."""
    rows = []
    with open(path, newline="", encoding="utf-8") as f:
        for i, rec in enumerate(csv.DictReader(f), start=2):
            name = (rec.get("common_name") or "").strip()
            try:
                origin = (rec.get("origin") or "").strip().lower()
                temp = (rec.get("temperature") or "").strip().lower()
                moist = (rec.get("moisture") or "").strip().lower()
                tdeg = int((rec.get("temperature_degree") or "0").strip() or 0)
                mdeg = int((rec.get("moisture_degree") or "0").strip() or 0)
                if not name:
                    raise ValueError("missing common_name")
                if origin not in ORIGIN_COLOR:
                    raise ValueError(f"bad origin {origin!r}")
                if temp not in TEMP_MAP:
                    raise ValueError(f"bad temperature {temp!r}")
                if moist not in MOIST_MAP:
                    raise ValueError(f"bad moisture {moist!r}")
                if not (0 <= tdeg <= 3 and 0 <= mdeg <= 3):
                    raise ValueError("degrees must be 0-3")
            except (ValueError, KeyError) as e:
                print(f"SKIP row {i} ({name or '?'}): {e}", file=sys.stderr)
                continue
            rows.append({
                "name": name,
                "latin": (rec.get("latin") or "").strip(),
                "origin": origin,
                "x": MOIST_MAP[moist] * mdeg,   # moistening negative, drying positive
                "y": TEMP_MAP[temp] * tdeg,     # cooling negative, warming positive
                "confidence": (rec.get("confidence") or "documented").strip().lower(),
            })
    return rows


def apply_jitter(rows):
    """Separate coincident points with small deterministic offsets."""
    groups = defaultdict(list)
    for r in rows:
        groups[(r["x"], r["y"])].append(r)
    for (x, y), members in groups.items():
        if len(members) < 2:
            continue
        for k, r in enumerate(members):
            angle = 2 * math.pi * k / len(members) + 0.7
            radius = 0.13 * (1 + 0.3 * k)  # spiral: room for big clusters
            r["jx"] = x + radius * math.cos(angle)
            r["jy"] = y + radius * math.sin(angle)
    for r in rows:
        r.setdefault("jx", r["x"])
        r.setdefault("jy", r["y"])
    return rows


def set_alignment(ann):
    dx, dy = ann.xyann
    ann.set_ha("right" if dx < 0 else ("left" if dx > 0 else "center"))
    ann.set_va("top" if dy < 0 else ("bottom" if dy > 0 else "center"))


def place_labels(fig, ax, anns, point_xy, obstacles=()):
    """Greedy nudge pass: reduce label-label, label-point, label-obstacle collisions."""
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    dpi_scale = fig.dpi / 72.0
    point_boxes = []
    for (x, y) in point_xy:
        px, py = ax.transData.transform((x, y))
        point_boxes.append(Bbox([[px - 11, py - 11], [px + 11, py + 11]]))
    for t in obstacles:
        point_boxes.append(t.get_window_extent(renderer))

    def expand(b, pad=2):
        return Bbox.from_bounds(b.x0 - pad, b.y0 - pad, b.width + 2 * pad, b.height + 2 * pad)

    for _ in range(35):
        fig.canvas.draw()
        boxes = [a.get_window_extent(renderer) for a in anns]
        moved = 0
        for i, a in enumerate(anns):
            base = boxes[i]
            base_exp = expand(base, 1.5)

            def conflicts(b):
                n = 0
                for j, b2 in enumerate(boxes):
                    if j != i and expand(b2, 1.5).overlaps(expand(b, 1.5)):
                        n += 1
                for pb in point_boxes:
                    if b.overlaps(pb):
                        n += 1
                return n

            if conflicts(base_exp) == 0:
                continue
            odx, ody = a.xyann
            best_off, best_conf = (odx, ody), conflicts(base_exp)
            for dx, dy in OFFSET_CANDIDATES:
                if (dx, dy) == (odx, ody):
                    continue
                shift = [(dx - odx) * dpi_scale, (dy - ody) * dpi_scale]
                cand = Bbox.from_bounds(base.x0 + shift[0], base.y0 + shift[1],
                                        base.width, base.height)
                c = conflicts(expand(cand, 1.5))
                if c < best_conf:
                    best_conf, best_off = c, (dx, dy)
            if best_off != (odx, ody):
                a.xyann = best_off
                set_alignment(a)
                moved += 1
        if moved == 0:
            break


def build_chart(rows, out_path):
    n_old = sum(1 for r in rows if r["origin"] == "old_world")
    n_new = len(rows) - n_old
    n_inferred = sum(1 for r in rows if r["confidence"] == "inferred")

    fig, ax = plt.subplots(figsize=(22, 15), dpi=150)
    ax.set_xlim(-3.6, 3.6)
    ax.set_ylim(-3.6, 3.6)
    fig.subplots_adjust(top=0.885, bottom=0.115, left=0.105, right=0.96)

    # Quadrant tints
    for (x0, y0, w, h, tint, qname) in QUADRANTS:
        ax.add_patch(Rectangle((x0, y0), w, h, facecolor=tint,
                               edgecolor="none", alpha=0.55, zorder=0))
    # Quadrant names along the central cross (outer corners stay clear for points)
    qtexts = [
        ax.text(-1.7, 0.26, "warming & moistening", ha="center", va="center",
                fontsize=13, style="italic", color="#33691e", alpha=0.9, zorder=2),
        ax.text(1.7, 0.26, "warming & drying", ha="center", va="center",
                fontsize=13, style="italic", color="#e65100", alpha=0.9, zorder=2),
        ax.text(-1.7, -0.26, "cooling & moistening", ha="center", va="center",
                fontsize=13, style="italic", color="#1565c0", alpha=0.9, zorder=2),
        ax.text(1.7, -0.26, "cooling & drying", ha="center", va="center",
                fontsize=13, style="italic", color="#5e3554", alpha=0.9, zorder=2),
    ]

    # Grid and ticks
    ax.set_xticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_yticks([-3, -2, -1, 0, 1, 2, 3])
    ax.set_xticklabels(["strongly\nmoistening", "moistening", "slightly\nmoistening",
                        "neutral", "slightly\ndrying", "drying", "strongly\ndrying"],
                       fontsize=10)
    ax.set_yticklabels(["strongly\ncooling", "cooling", "slightly\ncooling",
                        "neutral", "slightly\nwarming", "warming", "strongly\nwarming"],
                       fontsize=10)
    ax.grid(True, which="major", color="#666666", alpha=0.18, lw=0.7)
    ax.axhline(0, color="#555555", lw=1.1, ls="--", alpha=0.6, zorder=1)
    ax.axvline(0, color="#555555", lw=1.1, ls="--", alpha=0.6, zorder=1)
    ax.set_facecolor("#fbfbf9")
    for spine in ax.spines.values():
        spine.set_color("#999999")


    # Points + labels
    anns = []
    for origin in ("old_world", "new_world"):
        color = ORIGIN_COLOR[origin]
        for r in rows:
            if r["origin"] != origin:
                continue
            marker = "o" if origin == "old_world" else "^"
            inferred = r["confidence"] == "inferred"
            ax.scatter(r["jx"], r["jy"], s=150, marker=marker,
                       facecolors=("none" if inferred else color),
                       edgecolors=color, linewidths=2.2 if inferred else 1.4,
                       zorder=6)
            ann = ax.annotate(r["name"], xy=(r["jx"], r["jy"]),
                              xytext=(8, 6), textcoords="offset points",
                              fontsize=12, color="#1a1a1a", zorder=7,
                              fontweight="medium")
            set_alignment(ann)
            anns.append((ann, r))

    place_labels(fig, ax, [a for a, _ in anns],
                 [(r["jx"], r["jy"]) for _, r in anns], obstacles=qtexts)

    # Leader lines for labels pushed far from their dot
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    for ann, r in anns:
        dx, dy = ann.xyann
        if math.hypot(dx, dy) < LEADER_DISTANCE_THRESHOLD:
            continue
        bbox = ann.get_window_extent(renderer)
        px, py = ax.transData.transform((r["jx"], r["jy"]))
        bx = min(max(px, bbox.x0), bbox.x1)
        by = min(max(py, bbox.y0), bbox.y1)
        (xd, yd), (xl, yl) = ax.transData.inverted().transform([(px, py), (bx, by)])
        ax.plot([xd, xl], [yd, yl], color="#999999", lw=0.6, alpha=0.7, zorder=4)

    # Titles
    fig.suptitle("Old World & New World Botanical Medicines by Traditional Energetics",
                 fontsize=23, fontweight="bold", y=0.965)
    fig.text(0.5, 0.912,
             f"{len(rows)} botanicals · vertical: warming (top) → cooling (bottom) · "
             f"horizontal: moistening (left) → drying (right) · "
             f"0 = neutral, 3 = strong · hollow markers = inferred/conflicted",
             ha="center", fontsize=13, color="dimgray")

    # Legend below the axes
    handles = []
    for origin in ("old_world", "new_world"):
        n = n_old if origin == "old_world" else n_new
        c = ORIGIN_COLOR[origin]
        m = "o" if origin == "old_world" else "^"
        handles.append(Line2D([0], [0], marker=m, color="none", markerfacecolor=c,
                              markeredgecolor=c, markersize=11,
                              label=f"{ORIGIN_LABEL[origin]} (n={n})"))
    handles.append(Line2D([0], [0], marker="o", color="none", markerfacecolor="white",
                          markeredgecolor="#444444", markersize=11,
                          label=f"inferred / conflicted (n={n_inferred})"))
    ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.05),
              ncol=3, frameon=False, fontsize=11.5)

    fig.text(0.5, 0.030,
             "Energetics synthesized from cited herbal materia medicas "
             "(verbatim source quotes in data/botanicals.csv) · "
             "generated by src/plot_chart.py",
             ha="center", fontsize=9.5, color="#777777")

    fig.savefig(out_path, dpi=150, facecolor="white")
    plt.close(fig)
    print(f"wrote {out_path} ({len(rows)} botanicals, {n_old} old / {n_new} new, "
          f"{n_inferred} inferred)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default=f"{PROJECT}/data/botanicals.csv")
    ap.add_argument("--out", default=f"{PROJECT}/output/botanical_energetics_chart.png")
    args = ap.parse_args()

    rows = load_rows(args.csv)
    if not rows:
        print("no valid rows loaded", file=sys.stderr)
        return 1
    apply_jitter(rows)
    build_chart(rows, args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
