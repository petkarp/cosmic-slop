"""Recalculate the COSMIC SLOP tables from the included samples."""
import csv
from pathlib import Path
from statistics import median


def rows(filename):
    with Path(__file__).with_name(filename).open() as stream:
        return list(csv.DictReader(stream))


def p95(values):
    # Same index convention as the performance dashboard.
    return sorted(values)[int(0.95 * len(values))]


intervals = rows("intervals.csv")
latency = rows("latency.csv")
for panel, period_ns in [("internal", 16666389), ("external", 16667778)]:
    gaps = [int(r[panel + "_ns"]) for r in intervals]
    times = [int(r[panel + "_ns"]) for r in latency]
    late = sum(2 * gap > 3 * period_ns for gap in gaps)
    slow = sum(t >= period_ns for t in times)
    print(f"{panel} · {len(gaps) * 1e9 / sum(gaps):.2f} FPS, "
          f"p95 {p95(gaps)/1e6:.2f} ms, late {late}/{len(gaps)}")
    print(f"  commit to presentation · median {median(times)/1e6:.2f} ms, "
          f"p95 {p95(times)/1e6:.2f} ms, at least one refresh {slow}/{len(times)}")

drag = rows("divider.csv")
for key in list(drag[0])[1:]:
    error = [abs(int(r[key]) - int(r["target_px"])) for r in drag]
    print(f"{key} · median {median(error)} px, maximum {max(error)} px")

terminal = rows("terminal.csv")
for build in ["before", "f04e5b5"]:
    for mode in ["still", "moving"]:
        events = [int(r["elapsed_us"]) for r in terminal
                  if r["build"] == build and r["pointer"] == mode]
        bounds = [0, *events, 3_000_000]
        gap = max(b - a for a, b in zip(bounds, bounds[1:]))
        print(f"{build} {mode} · {len(events)} submissions, max gap {gap/1000:,.0f} ms")
