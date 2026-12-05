"""Import licensed stock food photos into the site.

Usage: python3 tools/import_photos.py <folder with downloaded originals>
Files are matched by the names in tools/photo_sources/sources.json (e.g. chicken-wings.jpg).
Each photo becomes site/assets/img/photos/<key>.webp (1600px) and <key>-800.webp,
and IMAGE_CREDITS.md is rewritten from sources.json. Then run tools/gen.py.
"""
import json, sys, pathlib, datetime
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'site/assets/img/photos'
KEYS = {'chicken-wings': 'wings', 'garlic-shrimp': 'shrimp', 'grilled-shrimp': 'shrimp-grilled', 'tacos': 'taco',
        'burger': 'burger', 'chicken-rice-bowl': 'bowl', 'breakfast-eggs': 'eggs', 'steak': 'steak',
        'ginger-garlic-peppers': 'ingredients', 'extra-meal-inspiration': 'extra'}

def main(src):
    src = pathlib.Path(src); OUT.mkdir(parents=True, exist_ok=True)
    sources = json.loads((ROOT / 'tools/photo_sources/sources.json').read_text())
    rows = []
    for s in sources:
        stem = pathlib.Path(s['filename']).stem
        found = [f for f in src.iterdir() if f.stem.lower() == stem and f.suffix.lower() in ('.jpg', '.jpeg', '.png', '.webp')]
        if not found:
            print('missing', s['filename']); continue
        im = ImageOps.exif_transpose(Image.open(found[0])).convert('RGB')
        key = KEYS.get(stem, stem)
        for w, suffix in ((1600, ''), (800, '-800')):
            c = im.copy(); c.thumbnail((w, w * 2))
            c.save(OUT / f'{key}{suffix}.webp', 'WEBP', quality=80, method=6)
        rows.append(f"| {key}.webp | {im.width}x{im.height} | [{s['source']}]({s['source']}) | Pexels License |")
        print('ok', key, im.size)
    (ROOT / 'IMAGE_CREDITS.md').write_text(
        '# Image sources and licenses\n\n'
        'Food photos are licensed stock used as serving suggestions. They are not photos of meals made with Kaani.\n'
        'Pexels License: free for commercial use, no attribution required, no resale of unaltered photos '
        '(https://www.pexels.com/license/).\n'
        'Bottle images are Dior\'s Homemade\'s own photos, cut out from the backgrounds without changing the labels.\n\n'
        f'Updated {datetime.date.today()}\n\n| File | Original size | Source | License |\n|---|---|---|---|\n' + '\n'.join(rows) + '\n')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'photos_in')
