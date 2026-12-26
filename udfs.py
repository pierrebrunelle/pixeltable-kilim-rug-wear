"""UDFs and types for the kilim wear labels."""

from typing import TypedDict

import pixeltable as pxt

CATEGORIES = ('fraying', 'hole', 'stain', 'worn pile')


# One marked box: [x, y, width, height] in pixels, and what is wrong there.
Mark = TypedDict('Mark', {'bbox': list[int], 'category': str})


@pxt.udf
def worn_pct(boxes: list, width: int, height: int) -> float:
    """Share of the photo covered by the marked boxes, in percent. Overlaps count twice."""
    area = sum(b['bbox'][2] * b['bbox'][3] for b in boxes)
    return round(100.0 * area / (width * height), 2)


@pxt.udf
def wear_prompt(name: str, note: str | None, boxes: list) -> str:
    """The question for the local model: what was marked, and what the weaver wrote."""
    marks = ', '.join(b['category'] for b in boxes) or 'nothing marked'
    return (
        f'A kilim rug named {name} has these wear marks: {marks}. Note: {note or "none"}. '
        'Which one should be repaired first, and why? Answer in one short sentence.'
    )
