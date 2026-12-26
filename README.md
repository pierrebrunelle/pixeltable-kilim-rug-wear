<!-- pixeltable-example-app: 20261226-kilim-rug-wear -->
# Kilim rug wear marks labeling round-trip built with Pixeltable

![Kilim rug wear marks labeling round-trip built with Pixeltable](.github/social-preview.png)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-kilim-rug-wear?quickstart=1)
[![Built with Pixeltable](https://img.shields.io/badge/built%20with-Pixeltable-5b4bff)](https://pixeltable.com)
[![PyPI - pixeltable](https://img.shields.io/pypi/v/pixeltable?label=pixeltable)](https://pypi.org/project/pixeltable/)
[![GitHub stars](https://img.shields.io/github/stars/pixeltable/pixeltable?style=social)](https://github.com/pixeltable/pixeltable)
[![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

Six kilim rugs come with photos and boxes around holes, stains, fraying and worn pile. roundtrip.py exports the labels as JSON Lines with export_json(), and a reviewer edits the file. import_json() loads the corrected file into a staging table, rows with an unknown rug or category are rejected, and only the rugs that differ are updated. Because every update is a table version, the diff command lists which boxes were added and removed between any two versions. The corrected boxes export as a COCO dataset with to_coco_dataset(). An unstored computed column asks a local Ollama model which wear mark to repair first, and it runs only when a query reads it. No HTTP server and no API key.

[Pixeltable](https://pixeltable.com) is open-source, Python-native **multimodal AI data infrastructure**: tables, incremental computed columns, UDFs, indexes and serving in one library, running locally or on Pixeltable Cloud.

> ⭐ **Like this example?** Star [pixeltable/pixeltable](https://github.com/pixeltable/pixeltable) on GitHub. It helps other developers find it.

## What this example shows

- **Incremental computed columns** powered by plain Python UDFs (`@pxt.udf`)
- **Multimodal media columns** with configurable media destinations
- **Versioning**: table history, snapshots and revert for an auditable trail
- **Importable UDF module**: UDFs live in `udfs.py`; tables and queries live in `app.py` (Pixeltable resolves UDFs by module path)
- **`pixeltable.toml`** declares a local database and a **Pixeltable Cloud** database, so the same code deploys with `pxt db update`



## What's inside

| File | What it is |
|------|------------|
| `.devcontainer/devcontainer.json` | GitHub Codespaces / Dev Container config: Python 3.12, installs `requirements.txt` |
| `.github/social-preview.png` | Social preview image (1280x640) |
| `CITATION.cff` | Citation metadata (authors, license, release date, keywords) |
| `app.py` | Tables declared as Python classes and `@pxt.query` functions |
| `data/photos/K1.png` | Sample data |
| `data/photos/K2.png` | Sample data |
| `data/photos/K3.png` | Sample data |
| `data/photos/K4.png` | Sample data |
| `data/photos/K5.png` | Sample data |
| `data/photos/K6.png` | Sample data |
| `data/rugs.json` | Sample data |
| `labels/round1.jsonl` | Sample data |
| `labels/round2.jsonl` | Sample data |
| `make_photos.py` | Draws the six sample kilims (data/photos/*.png), wear included |
| `pixeltable.toml` | Project config: the local database plus a Pixeltable Cloud database (sizing, deploy excludes) |
| `roundtrip.py` | Seed the rugs, export their labels, apply a corrected file, compare versions, export COCO |
| `udfs.py` | Pixeltable UDFs (`@pxt.udf`) in their own importable module, imported by `app.py` |
| `requirements.txt` / `pyproject.toml` | Dependencies (`pixeltable>=0.7.27`) |

**Tables**

| Table | Stored columns | Computed columns |
|-------|---------|------------------|
| `rugs` | `rug_id`, `name`, `photo`, `note`, `boxes`, `reviewer` | `mark_count`, `worn`, `second_look` |
| `rounds` | `round_id`, `source_file`, `rows_read`, `rows_changed`, `rows_rejected` | - |

## Run in your browser (GitHub Codespaces)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/pierrebrunelle/pixeltable-kilim-rug-wear?quickstart=1)

1. Click **Open in GitHub Codespaces** above (or [this link](https://codespaces.new/pierrebrunelle/pixeltable-kilim-rug-wear?quickstart=1)). The dev container installs Python 3.12 and `pixeltable>=0.7.27` from `requirements.txt`.
2. In the codespace terminal, create the tables, seed them and run the app:

   ```bash
   pxt schema update app.py kilims
   python roundtrip.py seed
   python roundtrip.py export                         # writes output/labels.jsonl
   python roundtrip.py apply labels/round1.jsonl      # Elif's corrections; one row is rejected
   python roundtrip.py apply labels/round2.jsonl
   python roundtrip.py diff                           # boxes added and removed since version 1
   python roundtrip.py worn
   python roundtrip.py coco                           # writes output/coco/
   # optional, needs a local Ollama server
   ollama pull llama3.2:3b
   python roundtrip.py ask K2
   ```


## Quickstart

Requires Python 3.11+ and `pixeltable>=0.7.27`.

```bash
git clone https://github.com/pierrebrunelle/pixeltable-kilim-rug-wear.git
cd pixeltable-kilim-rug-wear
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Create the tables in a local catalog directory named `kilims`
pxt schema update app.py kilims

python roundtrip.py seed
python roundtrip.py export                         # writes output/labels.jsonl
python roundtrip.py apply labels/round1.jsonl      # Elif's corrections; one row is rejected
python roundtrip.py apply labels/round2.jsonl
python roundtrip.py diff                           # boxes added and removed since version 1
python roundtrip.py worn
python roundtrip.py coco                           # writes output/coco/
# optional, needs a local Ollama server
ollama pull llama3.2:3b
python roundtrip.py ask K2
```

## Deploy to Pixeltable Cloud

The same `app.py` runs on [Pixeltable Cloud](https://pixeltable.com). Sign in (or get a free trial database with `pxt new`), point the second database entry in `pixeltable.toml` at your own database, then deploy:

```bash
pxt login                       # or: export PIXELTABLE_API_KEY=<your-api-key>
# edit pixeltable.toml: name = 'pxt://<your-org>:<your-db>'
pxt db update pxt://<your-org>:<your-db>                 # build the image and upload the project
pxt schema update app.py pxt://<your-org>:<your-db>       # create the tables at the database root (no per-app folder)
```

Keep keys in environment variables or `pxt secret set`, never in code.

## Code walkthrough

**1. Business logic is plain Python, in `udfs.py`.** A `@pxt.udf` function can be used as a column expression. Pixeltable records UDFs by module path (`udfs.worn_pct`), so they live in their own importable module rather than inline in the app: the daemon, serving workers and Pixeltable Cloud import it again by that path.

```python
# udfs.py
@pxt.udf
def worn_pct(boxes: list, width: int, height: int) -> float:
    """Share of the photo covered by the marked boxes, in percent. Overlaps count twice."""
    area = sum(b['bbox'][2] * b['bbox'][3] for b in boxes)
    return round(100.0 * area / (width * height), 2)
```

**2. Tables are Python classes (`app.py`).** Annotated attributes are stored columns; attributes assigned an expression are **computed columns** (`mark_count`, `worn`, `second_look`), evaluated incrementally on every insert or update and recomputed when their inputs change.

```python
# app.py
class Rugs(TableModel, name='rugs'):
    rug_id = pxt.Column(type=pxt.String, primary_key=True)
    name: pxt.String
    photo: pxt.Image
    note: pxt.String | None
    boxes: pxt.Json[list[Mark]]
    reviewer: pxt.String | None
    mark_count = boxes.len()
    width = photo.width
    height = photo.height
    worn = worn_pct(boxes, width, height)
    # Not stored: the local model runs only when a query reads this column.
    second_look = pxt.Column(
        value=ollama.chat(
            [{'role': 'user', 'content': wear_prompt(name, note, boxes)}],
            model='llama3.2:3b',
            options={'temperature': 0, 'num_predict': 60},
        ),
        stored=False,
    )
```

## Learn more

- 🌐 Website: https://pixeltable.com
- 📚 Docs: https://docs.pixeltable.com
- 💻 Source: https://github.com/pixeltable/pixeltable (⭐ star it if Pixeltable is useful to you)
- 📦 PyPI: https://pypi.org/project/pixeltable/
- 🧩 More example apps: https://pierrebrunelle.github.io/awesome-pixeltable-apps/

**[More Pixeltable example apps →](https://pierrebrunelle.github.io/awesome-pixeltable-apps/)**

---

<sub>Built as part of a daily series of Pixeltable example apps · Pixeltable 0.7.27 · Python, incremental computed columns · Licensed under Apache-2.0.</sub>
