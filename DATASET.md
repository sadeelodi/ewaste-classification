# Dataset

## Public images

Tanzila Afrin and Azizul Abedin Azmi (2025), [Custom Bangladeshi E-Waste Image Dataset for Object Detection and Recognition](https://doi.org/10.17632/77383kmdnw.1), Mendeley Data, V1. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Underlying Roboflow export](https://universe.roboflow.com/azizul-abedin-azmi-uwbiw/e-waste-uvzkj/dataset/5).

The archive contains YOLO labels. The authors report stretching, auto-orientation and auto-contrast. The original train folder contains augmented triples and is excluded. We pool valid and test for a new classification benchmark. Only frames with one annotation in the approved classes are imported. We keep full frames because inference will see a camera view. The samples are unchanged JPEGs from this export. Remove the test_ or valid_ prefix to find each original in that folder's images directory. Retain attribution and indicate changes on redistribution.

If automatic download fails, save the publisher's **E-Waste Dataset (2).zip** as `data/source.zip` and rerun the download module. The script verifies the publisher's SHA-256 checksum. Do not use an outer ZIP containing the archive.

## Personal images

Source reserved for Sadeel Odi's own photographs. All rights reserved unless explicitly released. Keep these local. Use JPEG or PNG, one item per frame. Put every view of one physical item under the same ID, for example `data/raw/mouse/own/mouse-a/warm.jpg`. Take warm, cool, dim, bright and shadowed views of different devices on varied backgrounds. Use anonymous filenames because the CSV includes paths. Rerun the split before training. Never add augmented copies here.

## Evaluation limits

The manual series file groups visually related capture sequences in filename time order and excludes obvious mixed piles. These are approximate scene groups. The source provides no physical device IDs. Some views may still show the same device across groups. The green backdrop, few independent scenes and upstream contrast adjustment limit conclusions about real lighting. Add more distinct items before relying on model comparisons.

The audit removes byte-identical copies and connects perceptual hashes within six bits, including transitive matches and known series. Conflicting groups are excluded. Inspect `data/reports/audit.csv` for false matches and unreadable files. The split targets 70/15/15 separately per class with seed 42. Whole groups take priority. Use the CSV group column for future cross-validation. Freeze the split before model selection.

<!-- generated -->
## Last audit

| Class | Train | Val | Test | Total | Groups |
|---|---:|---:|---:|---:|---:|
| battery | 33 | 7 | 7 | 47 | 8 |
| keyboard | 17 | 13 | 9 | 39 | 3 |
| mobile | 31 | 6 | 7 | 44 | 9 |
| mouse | 20 | 4 | 5 | 29 | 8 |
| pcb | 41 | 8 | 8 | 57 | 8 |
| Total | 142 | 38 | 36 | 216 | 36 |

- mendeley retained images — 216
- own retained images — 0
- unreadable files — 0
- mixed scene files — 14
- exact pairs — 0
- near pairs — 171
- label conflict files — 0
