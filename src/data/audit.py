"""Identify connected groups before assigning splits."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import imagehash
from PIL import Image, ImageOps

from .download import LABELS, RAW


def read_rgb(path):
    with Image.open(path) as image:
        return ImageOps.exif_transpose(image).convert("RGB")


def audit(raw=RAW, series=None):
    series = series or {}
    rows, issues = [], []
    for path in sorted(raw.rglob("*")):
        if not path.is_file() or path.name.startswith("."):
            continue
        parts = path.relative_to(raw).parts
        label = parts[0]
        if label not in LABELS.values():
            raise ValueError(f"Unknown class: {label}")
        if len(parts) == 3 and parts[1] == "mendeley":
            key = series[path.name]
        elif len(parts) == 4 and parts[1] == "own":
            key = f"own/{label}/{parts[2]}"
        else:
            raise ValueError(f"Check source and item folder: {path}")
        try:
            phash = int(str(imagehash.phash(read_rgb(path))), 16)
        except (OSError, ValueError, Image.DecompressionBombError):
            issues.append(("unreadable", path, ""))
            continue
        if key == "exclude":
            issues.append(("mixed scene", path, ""))
            continue
        rows.append(dict(path=path.as_posix(), label=label, source=parts[1],
                         series=key, sha256=sha256(path.read_bytes()).hexdigest(),
                         phash=phash))
    return rows, issues


def group_images(rows, issues, threshold=6):
    parent = list(range(len(rows)))

    def root(i):
        while parent[i] != i:
            i = parent[i]
        return i

    # Merge chains too, even when the endpoints do not look alike.
    for i, row in enumerate(rows):
        for j in range(i):
            other = rows[j]
            distance = (row["phash"] ^ other["phash"]).bit_count()
            exact = row["sha256"] == other["sha256"]
            if exact or distance <= threshold:
                reason = "exact" if exact else f"near ({distance})"
                issues.append((reason, row["path"], other["path"]))
            elif row["series"] != other["series"]:
                continue
            parent[root(i)] = root(j)

    groups = defaultdict(list)
    for i, row in enumerate(rows):
        groups[root(i)].append(row)
    keep = []
    for group in groups.values():
        if len({r["label"] for r in group}) > 1:
            issues.extend(("label conflict", r["path"], "") for r in group)
            continue
        seen = set()
        for row in group:
            if row["sha256"] not in seen:
                row["group"] = group[0]["sha256"]
                keep.append(row)
                seen.add(row["sha256"])
    return keep


def run():
    with open("data/series.csv") as f:
        series = {r["filename"]: r["series"] for r in csv.DictReader(f)}
    rows, issues = audit(RAW, series)
    keep = group_images(rows, issues)
    report = Path("data/reports/audit.csv")
    report.parent.mkdir(exist_ok=True, parents=True)
    with report.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["reason", "path", "related"])
        writer.writerows(issues)
    return keep, issues
