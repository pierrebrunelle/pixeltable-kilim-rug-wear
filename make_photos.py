"""Draws the six sample kilims (data/photos/*.png), wear included."""

import random
from pathlib import Path

from PIL import Image, ImageDraw

PALETTES = [
    ('#8c2f24', '#e0b04a', '#23405c'),
    ('#2f5d50', '#d98a3d', '#efe3c8'),
    ('#5b2a4a', '#d9c27a', '#a8452f'),
    ('#1f3a5f', '#c44536', '#e9d8a6'),
    ('#6b4226', '#e6ccb2', '#386641'),
    ('#7a1f3d', '#f2a65a', '#2a4d69'),
]
WEAR = {
    'K1': [('hole', (60, 70, 40, 30))],
    'K2': [('fraying', (0, 210, 320, 28)), ('stain', (190, 90, 60, 50))],
    'K3': [('worn pile', (110, 80, 100, 70))],
    'K4': [('stain', (30, 40, 50, 44)), ('hole', (230, 150, 26, 26))],
    'K5': [],
    'K6': [('fraying', (0, 0, 320, 22)), ('worn pile', (80, 120, 150, 60))],
}


def draw(rug_id: str, palette: tuple[str, str, str]) -> Image.Image:
    img = Image.new('RGB', (320, 240), palette[0])
    d = ImageDraw.Draw(img)
    for y in range(0, 240, 48):
        for x in range(-24, 344, 48):
            d.polygon([(x + 24, y), (x + 48, y + 24), (x + 24, y + 48), (x, y + 24)], fill=palette[1])
            d.polygon([(x + 24, y + 12), (x + 36, y + 24), (x + 24, y + 36), (x + 12, y + 24)], fill=palette[2])
    rng = random.Random(rug_id)
    for kind, (x, y, w, h) in WEAR[rug_id]:
        if kind == 'hole':
            d.ellipse([x, y, x + w, y + h], fill='#120c08')
        elif kind == 'stain':
            d.ellipse([x, y, x + w, y + h], fill='#4a3a2a')
        elif kind == 'worn pile':
            for _ in range(w * h // 6):
                px, py = x + rng.randrange(w), y + rng.randrange(h)
                d.line([px, py, px + 4, py], fill='#cbbfa8')
        else:
            for px in range(x, x + w, 5):
                d.line([px, y, px + rng.randint(-4, 4), y + rng.randint(h // 2, h)], fill='#f4ecdc', width=2)
    return img


if __name__ == '__main__':
    out = Path(__file__).parent / 'data' / 'photos'
    out.mkdir(parents=True, exist_ok=True)
    for (rug_id, _), palette in zip(WEAR.items(), PALETTES, strict=True):
        draw(rug_id, palette).save(out / f'{rug_id}.png')
    print(f'{len(WEAR)} photos in {out}')
