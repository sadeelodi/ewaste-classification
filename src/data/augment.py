"""Preview training transformations without writing to raw data."""
import csv
import random
from pathlib import Path

from PIL import Image, ImageEnhance, ImageOps

from .audit import read_rgb


def lighting(image, brightness, warmth):
    red, green, blue = image.split()
    red = red.point(lambda x: x * (1 + warmth))
    blue = blue.point(lambda x: x * (1 - warmth))
    tinted = Image.merge("RGB", (red, green, blue))
    return ImageEnhance.Brightness(tinted).enhance(brightness)


def transform(image, split, rng):
    if split in ("val", "test"):
        return image
    if split != "train":
        raise ValueError("Unknown split")
    if rng.random() < 0.5:
        image = ImageOps.mirror(image)
    if rng.random() < 0.5:
        image = ImageOps.flip(image)
    image = image.rotate(rng.uniform(-12, 12), Image.Resampling.BILINEAR,
                         fillcolor=image.getpixel((0, 0)))
    w, h = image.size
    scale = rng.uniform(0.85, 1)
    cw, ch = max(1, round(w * scale)), max(1, round(h * scale))
    x, y = rng.randint(0, w - cw), rng.randint(0, h - ch)
    image = image.crop((x, y, x + cw, y + ch)).resize((w, h))
    return lighting(image, rng.uniform(0.65, 1.35), rng.uniform(-0.2, 0.2))


def main():
    rng = random.Random(42)
    output = Path("data/preview")
    output.mkdir(exist_ok=True)
    seen = set()
    with open("data/splits/splits.csv") as f:
        for row in csv.DictReader(f):
            label = row["label"]
            if row["split"] != "train" or label in seen:
                continue
            seen.add(label)
            image = read_rgb(row["path"])
            image.save(output / f"{label}-original.png")
            transform(image, row["split"], rng).save(output / f"{label}-augmented.png")
    print("Training previews saved to", output)


if __name__ == "__main__":
    main()
