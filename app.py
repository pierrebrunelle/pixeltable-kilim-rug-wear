"""Kilim wear labels: rug photos with marked boxes, and a log of review rounds."""

import pixeltable as pxt
from pixeltable.functions import ollama

from udfs import Mark, wear_prompt, worn_pct

TableModel = pxt.model_base()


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


class Rounds(TableModel, name='rounds'):
    round_id = pxt.Column(type=pxt.String, primary_key=True)
    source_file: pxt.String
    rows_read: pxt.Int
    rows_changed: pxt.Int
    rows_rejected: pxt.Int


def labels() -> pxt.Query:
    """What a reviewer edits: one row per rug, with the photo's location."""
    return Rugs.order_by(Rugs.rug_id).select(Rugs.rug_id, Rugs.name, Rugs.photo, Rugs.boxes, Rugs.reviewer)


def most_worn(limit: int) -> pxt.Query:
    """Rugs with the largest marked area first."""
    return Rugs.order_by(Rugs.worn, asc=False).select(Rugs.rug_id, Rugs.name, Rugs.mark_count, Rugs.worn).limit(limit)


def coco_rows() -> pxt.Query:
    """One Json value per rug, in the shape to_coco_dataset() expects."""
    return Rugs.order_by(Rugs.rug_id).select({'image': Rugs.photo, 'annotations': Rugs.boxes})
