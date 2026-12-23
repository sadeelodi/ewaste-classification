"""Audit the raw data and assign whole groups per class."""
import csv
import random
from collections import Counter, defaultdict
from pathlib import Path

from .audit import run
from .download import LABELS

SPLITS = ("train", "val", "test")
SEED = 42


def assign(rows, seed=SEED):
    rng = random.Random(seed)
    for label in sorted(LABELS.values()):
        groups = defaultdict(list)
        for row in rows:
            if row["label"] == label:
                groups[row["group"]].append(row)
        if len(groups) < 3:
            raise ValueError(f"{label} needs at least three independent groups")
        sizes = [len(group) for group in groups.values()]
        target = [sum(sizes) * fraction for fraction in (0.70, 0.15, 0.15)]
        best = float("inf")
        # Try different orders. Reserve one group for each remaining empty split.
        order = list(range(len(sizes)))
        for _ in range(500):
            rng.shuffle(order)
            counts = [0, 0, 0]
            choices = {}
            for index, group in enumerate(order):
                empty = [k for k in range(3) if not counts[k]]
                allowed = empty if len(order) - index == len(empty) else range(3)
                k = max(allowed, key=lambda k: target[k] - counts[k])
                counts[k] += sizes[group]
                choices[group] = SPLITS[k]
            error = sum((a - b) ** 2 for a, b in zip(counts, target))
            if error < best:
                best, allocation = error, choices
        for i, group in enumerate(groups.values()):
            for row in group:
                row["split"] = allocation[i]


def summary(rows, issues):
    lines = ["## Last audit", "", "| Class | Train | Val | Test | Total | Groups |",
             "|---|---:|---:|---:|---:|---:|"]
    for label in sorted(LABELS.values()) + ["Total"]:
        subset = [r for r in rows if label == "Total" or r["label"] == label]
        counts = Counter(r["split"] for r in subset)
        groups = len({r["group"] for r in subset})
        values = [label, *(counts[s] for s in SPLITS), len(subset), groups]
        lines.append("| " + " | ".join(map(str, values)) + " |")
    lines.append("")
    for source in ("mendeley", "own"):
        lines.append(f"- {source} retained images — {sum(r['source'] == source for r in rows)}")
    for reason in ("unreadable", "mixed scene", "exact", "near", "label conflict"):
        unit = "pairs" if reason in ("exact", "near") else "files"
        lines.append(f"- {reason} {unit} — {sum(a.startswith(reason) for a, _, _ in issues)}")
    return "\n".join(lines) + "\n"


def main():
    rows, issues = run()
    assign(rows)
    path = Path("data/splits/splits.csv")
    path.parent.mkdir(exist_ok=True)
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    report = summary(rows, issues)
    doc = Path("DATASET.md")
    marker = "<!-- generated -->"
    doc.write_text(doc.read_text().split(marker)[0] + marker + "\n" + report)
    print(report)


if __name__ == "__main__":
    main()
