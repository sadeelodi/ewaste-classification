import csv
import random
from itertools import combinations

import pytest
from PIL import Image

from src.data.audit import audit, group_images
from src.data.augment import lighting, transform
from src.data.split import assign


def test_published_split():
    with open("data/splits/splits.csv") as f:
        rows = list(csv.DictReader(f))
    assert len({r["path"] for r in rows}) == len(rows)
    assert len({r["sha256"] for r in rows}) == len(rows)
    for a, b in combinations(rows, 2):
        if a["split"] != b["split"]:
            assert a["group"] != b["group"]
            assert a["series"] != b["series"]
            assert (int(a["phash"]) ^ int(b["phash"])).bit_count() > 6
    for label in {r["label"] for r in rows}:
        assert {r["split"] for r in rows if r["label"] == label} == {"train", "val", "test"}


def test_corrupt_and_exact(tmp_path):
    item = tmp_path / "mouse/own/a"
    item.mkdir(parents=True)
    for name in ("warm.png", "copy.png"):
        Image.new("RGB", (20, 20), "red").save(item / name)
    (item / "broken.jpg").write_bytes(b"broken")
    rows, issues = audit(tmp_path)
    assert len(group_images(rows, issues)) == 1
    assert {reason for reason, _, _ in issues} == {"unreadable", "exact"}


def test_chain_and_item_identity():
    hashes = [0, 63, 4095, 2**64 - 1]
    rows = [dict(path=i, sha256=str(i), series=min(i, 2), label="pcb", phash=h)
            for i, h in enumerate(hashes)]
    assert len({r["group"] for r in group_images(rows, [])}) == 1
    rows[0]["label"] = "mobile"
    assert group_images(rows, []) == []


def test_seed_and_balance():
    rows = [dict(label=label, group=i) for label in ("battery", "keyboard", "mobile", "mouse", "pcb")
            for i in range(20)]
    assign(rows)
    first = [r.pop("split") for r in rows]
    assign(rows)
    assert first == [r["split"] for r in rows]
    assert first.count("train") == 70
    with pytest.raises(ValueError):
        assign(rows[:2])


@pytest.mark.parametrize("split", ["val", "test"])
def test_training_only(split):
    image = Image.new("RGB", (30, 30), (110, 110, 110))
    assert transform(image, split, random.Random(1)).tobytes() == image.tobytes()
    result = transform(image, "train", random.Random(1))
    assert result.size == image.size
    assert result.tobytes() != image.tobytes()
    r, g, b = lighting(image, 0.8, 0.1).getpixel((0, 0))
    assert b < g < r < 110
