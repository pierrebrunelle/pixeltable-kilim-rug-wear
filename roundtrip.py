"""Seed the rugs, export their labels, apply a corrected file, compare versions, export COCO.

Usage: python roundtrip.py seed | export | apply FILE | diff [FROM TO] | worn | ask RUG_ID | coco
Set KILIMS_TARGET to use another catalog directory, such as a hosted one.
"""

import json
import os
import shutil
import sys
from pathlib import Path

import pixeltable as pxt

from app import Rounds, Rugs, TableModel, coco_rows, labels, most_worn
from udfs import CATEGORIES

HERE = Path(__file__).parent
OUT = Path(os.environ.get('KILIMS_OUT', HERE / 'output'))
TARGET = os.environ.get('KILIMS_TARGET', 'kilims')
LABEL_TYPES = {'rug_id': pxt.String, 'boxes': pxt.Json, 'reviewer': pxt.String | None}


def seed() -> None:
    rows = json.loads((HERE / 'data' / 'rugs.json').read_text())
    for r in rows:
        r['photo'] = str(HERE / r['photo'])
    s = Rugs.insert(rows, if_exists='ignore').row_count_stats
    print(f'inserted {s.inserted_rows} rugs, skipped {s.skipped_rows}')


def export() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / 'labels.jsonl'
    pxt.io.export_json(labels(), path)
    print(f'wrote {path} ({len(path.read_text().splitlines())} rugs)')


def problem(row: dict, known: set[str]) -> str | None:
    if row['rug_id'] not in known:
        return 'no such rug'
    bad = sorted({b['category'] for b in row['boxes']} - set(CATEGORIES))
    return f'unknown category {bad}' if bad else None


def apply(file: str) -> None:
    """Import the corrected file into a staging table, then update only the rugs that differ."""
    staging = f'{TARGET}/incoming'
    pxt.drop_table(staging, if_not_exists='ignore')
    new = pxt.io.import_json(staging, file, schema_overrides=LABEL_TYPES, primary_key='rug_id')
    current = {r['rug_id']: r for r in Rugs.select(Rugs.rug_id, Rugs.boxes, Rugs.reviewer).collect()}
    changed, rejected = [], 0
    for row in new.order_by(new.rug_id).select(new.rug_id, new.boxes, new.reviewer).collect():
        why = problem(row, set(current))
        if why:
            rejected += 1
            print(f'  {row["rug_id"]}: rejected, {why}')
        elif row != current[row['rug_id']]:
            changed.append(row)
    if changed:
        Rugs.batch_update(changed)
    Rounds.insert(
        [
            {
                'round_id': Path(file).stem,
                'source_file': Path(file).name,
                'rows_read': new.count(),
                'rows_changed': len(changed),
                'rows_rejected': rejected,
            }
        ],
        if_exists='ignore',  # applying a file twice logs it once
    )
    pxt.drop_table(staging)
    print(f'{Path(file).name}: {len(changed)} rugs changed, {rejected} rejected')


def diff(first: int | None = None, last: int | None = None) -> None:
    """Label changes between two versions of the rugs table (default: the first data version and now)."""
    path = f'{TARGET}/rugs'
    last = last or pxt.get_table(path).get_metadata()['version']
    first = first or 1

    def at(v: int) -> dict[str, list]:
        t = pxt.get_table(f'{path}:{v}')
        return {r['rug_id']: r['boxes'] for r in t.select(t.rug_id, t.boxes).collect()}

    before, after = at(first), at(last)
    print(f'version {first} -> {last}')
    for rug_id in sorted(after):
        old, new = before.get(rug_id, []), after[rug_id]
        for b in old:
            if b not in new:
                print(f'  {rug_id} - {b["category"]} {b["bbox"]}')
        for b in new:
            if b not in old:
                print(f'  {rug_id} + {b["category"]} {b["bbox"]}')


def worn() -> None:
    print(most_worn(10).collect())


def ask(rug_id: str) -> None:
    """Ask the local Ollama model about one rug. Reading the unstored column makes the call."""
    row = Rugs.where(Rugs.rug_id == rug_id).select(Rugs.name, answer=Rugs.second_look.message.content).collect()[0]
    print(f'{row["name"]}: {row["answer"]}')


def coco() -> None:
    """Write output/coco/{data.json,images/} with relative file names. Local databases only."""
    cached = coco_rows().to_coco_dataset()
    dest = OUT / 'coco'
    shutil.rmtree(dest, ignore_errors=True)
    (dest / 'images').mkdir(parents=True)
    data = json.loads(cached.read_text())
    for image in data['images']:
        src = Path(image['file_name'])
        shutil.copy(src, dest / 'images' / src.name)
        image['file_name'] = f'images/{src.name}'
    (dest / 'data.json').write_text(json.dumps(data, indent=1))
    print(f'{len(data["images"])} images, {len(data["annotations"])} boxes, {[c["name"] for c in data["categories"]]}')


COMMANDS = {'seed': seed, 'export': export, 'apply': apply, 'diff': diff, 'worn': worn, 'ask': ask, 'coco': coco}

if __name__ == '__main__':
    if len(sys.argv) < 2 or sys.argv[1] not in COMMANDS:
        sys.exit(__doc__)
    args = [int(a) if a.isdigit() else a for a in sys.argv[2:]]
    TableModel.bind_all(TARGET)
    COMMANDS[sys.argv[1]](*args)
