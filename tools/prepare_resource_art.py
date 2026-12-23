"""Register user-approved transparent cutouts; never reads or overwrites old art."""
import hashlib
import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
RESOURCE = ROOT / 'resource'
RUNTIME = RESOURCE / 'runtime'
# Manually inspected head bounds, excluding the hat and accessories. These are
# authoring coordinates in each cutout, not guesses from file numbering.
HEADS = {
    'office': [405, 415, 978, 875],
    'desktop': [380, 590, 900, 983],
    'normal': [356, 480, 875, 875],
    'late': [420, 400, 1000, 880],
    'sleep': [450, 355, 1090, 780],
    'late_scene': [341, 470, 900, 900],
    'happy': [372, 555, 875, 860],
}


def main():
    manifest = json.loads((RUNTIME / 'manifest.json').read_text(encoding='utf-8'))
    for item in manifest['assets']:
        kind = item['id']
        source = RESOURCE / 'cutouts' / (kind + '.png')
        image = Image.open(source).convert('RGBA')
        # Tiny alpha noise outside the subject is not a registration landmark.
        # The supplied cutout remains unchanged; only the runtime copy is fitted.
        bounds = image.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox()
        if not bounds:
            raise ValueError('Empty transparent cutout: ' + kind)
        x0, y0, x1, y1 = bounds
        head = HEADS[kind]
        scale = min(140 / (head[2] - head[0]), 272 / (x1-x0), 244 / (y1-y0))
        cropped = image.crop(bounds)
        size = (round(cropped.width * scale), round(cropped.height * scale))
        fitted = cropped.resize(size, Image.Resampling.LANCZOS)
        center = (head[0] + head[2]) / 2
        left = round(160 - (center-x0) * scale)
        top = 280 - size[1]
        if left < 12 or left + size[0] > 308 or top < 12:
            raise ValueError('Subject exceeds motion margin: ' + kind)
        canvas = Image.new('RGBA', (320, 320))
        canvas.alpha_composite(fitted, (left, top))
        canvas.save(RUNTIME / item['file'])
        item['cutout_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
        item['runtime_sha256'] = hashlib.sha256((RUNTIME / item['file']).read_bytes()).hexdigest()
        item['registration'] = {'head_box': head, 'visible_bounds': bounds,
                                'scale': scale, 'offset': [left, top], 'baseline': 280,
                                'head_width': (head[2]-head[0])*scale}
        print(kind, size, 'head width', round(item['registration']['head_width'], 1))
    icon = Image.open(RUNTIME / 'normal.png')
    icon.save(RUNTIME / 'icon.ico', sizes=[(16,16),(32,32),(48,48),(64,64),(128,128),(256,256)])
    (RUNTIME / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
