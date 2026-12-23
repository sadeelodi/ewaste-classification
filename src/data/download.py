"""Import single-object frames from a pinned Mendeley archive."""
from hashlib import sha256
from pathlib import Path
from subprocess import CalledProcessError, check_output
from zipfile import ZipFile

URL = ("https://data.mendeley.com/datasets/77383kmdnw/1/files/"
       "ad031b3c-13e5-4913-8cdd-71dccfab980f/file_downloaded")
DIGEST = "f73b30286225c208e98b34f81eb5ffef7baf79e883039d2087e8db53f6ee284e"
LABELS = {"0": "battery", "2": "keyboard", "6": "mobile", "7": "mouse", "9": "pcb"}
RAW = Path("data/raw")


def import_images(archive, raw):
    count = 0
    for name in sorted(archive.namelist()):
        # The upstream train folder already contains augmented triples.
        if not name.startswith(("valid/images/", "test/images/")) or not name.endswith(".jpg"):
            continue
        annotation = name.replace("/images/", "/labels/")[:-4] + ".txt"
        lines = archive.read(annotation).decode().strip().splitlines()
        if len(lines) != 1:
            continue
        label = LABELS.get(lines[0].split()[0])
        if label:
            folder = raw / label / "mendeley"
            folder.mkdir(parents=True, exist_ok=True)
            filename = name.split("/")[0] + "_" + Path(name).name
            (folder / filename).write_bytes(archive.read(name))
            count += 1
    return count


def main():
    path = Path("data/source.zip")
    path.parent.mkdir(exist_ok=True)
    if not path.exists():
        try:
            data = check_output(["curl", "-fsSL", "--retry", "2", "--max-time", "180", URL])
        except (OSError, CalledProcessError):
            raise SystemExit("Download failed. See DATASET.md for manual download.") from None
        if sha256(data).hexdigest() != DIGEST:
            raise SystemExit("Unexpected download. See DATASET.md for manual download.")
        path.write_bytes(data)
    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise SystemExit("Wrong archive checksum. See DATASET.md.")
    with ZipFile(path) as archive:
        print("Imported frames:", import_images(archive, RAW))


if __name__ == "__main__":
    main()
