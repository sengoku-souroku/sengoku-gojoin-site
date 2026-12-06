"""Deterministic, screen-only compositing; requires Pillow. No AI repainting.

Run from any directory. Original artwork and supplied sources are never written.
This produces the base set. Then run finalize-appstore-v13.py to apply the two
header repairs approved on 2026-12-06 and refresh the final upload-set evidence.
"""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import shutil
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ORIGINAL = ROOT / 'assets/appstore/v1.2-original'
SOURCES = ROOT / 'assets/appstore/v1.3-screen-sources/extracted/app_store_6_3_1206x2622'
OUTPUT = ROOT / 'assets/appstore/v1.3-final-1206x2622'
REVIEW = ROOT / 'assets/appstore/v1.3-review'
PAIRS = {
    '02_register.png': '02_entry.png',
    '04_detail.png': '04_detail.png',
    '07_premium_books.png': '07_books.png',
    '08_premium_pdf_layout.png': '08_pdf_settings.png',
    '10_premium_pdf_preview.png': '10_pdf_preview.png',
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def component(binary, seed):
    """Scanline connected component. Avoid Pillow's large-image floodfill cost."""
    w, h = binary.size
    data = binary.tobytes()
    seen = bytearray(w * h)
    stack = [seed]
    while stack:
        x, y = stack.pop()
        i = y * w + x
        if not data[i] or seen[i]:
            continue
        left = right = x
        while left > 0 and data[y*w+left-1] and not seen[y*w+left-1]:
            left -= 1
        while right+1 < w and data[y*w+right+1] and not seen[y*w+right+1]:
            right += 1
        seen[y*w+left:y*w+right+1] = b'\xff' * (right-left+1)
        for yy in (y-1, y+1):
            if not 0 <= yy < h:
                continue
            xx = left
            while xx <= right:
                ii = yy*w+xx
                if data[ii] and not seen[ii]:
                    stack.append((xx, yy))
                    xx += 1
                    while xx <= right and data[yy*w+xx] and not seen[yy*w+xx]:
                        xx += 1
                else:
                    xx += 1
    return Image.frombytes('L', (w, h), bytes(seen))


def screen_mask(original):
    # The original black bezel is a closed boundary around the light display.
    threshold = original.convert('L').point(lambda v: 255 if v > 130 else 0)
    light = component(threshold, (450, 1040))
    w, h = light.size
    rows = light.tobytes()
    silhouette = bytearray(w*h)
    for y in range(h):
        row = rows[y*w:(y+1)*w]
        left, right = row.find(b'\xff'), row.rfind(b'\xff')
        if left >= 0:
            silhouette[y*w+left:y*w+right+1] = b'\xff' * (right-left+1)
    mask = Image.frombytes('L', (w, h), bytes(silhouette))
    x0, y0, x1, y1 = mask.getbbox()
    assert 260 <= x0 <= 285 and 900 <= y0 <= 975, (x0, y0, x1, y1)
    assert 915 <= x1 <= 945 and 2300 <= y1 <= 2400, (x0, y0, x1, y1)
    # Retain the physical camera/island, including its one-pixel antialias edge.
    roi = (450, 940, 750, 1050)
    dark = original.crop(roi).convert('L').point(lambda v: 255 if v < 90 else 0)
    island = component(dark, (150, 60))
    ibox = island.getbbox()
    assert ibox and 150 <= ibox[2]-ibox[0] <= 220, ibox
    island = island.filter(ImageFilter.MaxFilter(3))
    keep = Image.new('L', original.size, 0)
    keep.paste(island, roi[:2])
    return ImageChops.subtract(mask, keep), (x0, y0, x1, y1), ibox


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--inspect-only', action='store_true')
    args = parser.parse_args()
    records = []
    originals = sorted(ORIGINAL.glob('*.png'))
    assert len(originals) == 10
    if not args.inspect_only:
        OUTPUT.mkdir(exist_ok=True)
        REVIEW.mkdir(exist_ok=True)
        (REVIEW / 'masks').mkdir(exist_ok=True)
    for original_path in originals:
        original = Image.open(original_path).convert('RGB')
        assert original.size == (1206, 2622)
        record = {'file': original_path.name, 'originalSha256': digest(original_path)}
        if original_path.name in PAIRS:
            source_path = SOURCES / PAIRS[original_path.name]
            mask, box, island_box = screen_mask(original)
            print(original_path.name, 'display', box, 'island-local', island_box, flush=True)
            record.update(source=source_path.name, sourceSha256=digest(source_path),
                          displayBox=list(box), islandLocalBox=list(island_box))
            if args.inspect_only:
                continue
            source = Image.open(source_path).convert('RGB')
            destination_ratio = (box[2]-box[0]) / (box[3]-box[1])
            source_ratio = source.width / source.height
            if destination_ratio >= source_ratio:
                crop_h = source.width / destination_ratio
                crop_box = [0, (source.height-crop_h)/2, source.width, (source.height+crop_h)/2]
            else:
                crop_w = source.height * destination_ratio
                crop_box = [(source.width-crop_w)/2, 0, (source.width+crop_w)/2, source.height]
            record['sourceFitCropBox'] = [round(v, 4) for v in crop_box]
            # Isotropic scaling; crop only the excess top/bottom blank margins.
            fitted = ImageOps.fit(source, (box[2]-box[0], box[3]-box[1]),
                                  method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
            layer = original.copy()
            layer.paste(fitted, box[:2])
            final = Image.composite(layer, original, mask)
            final.save(OUTPUT / original_path.name)
            mask.save(REVIEW / 'masks' / original_path.name)
            diff = ImageChops.difference(original, final)
            channels = diff.split()
            changed = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2]).point(lambda v: 255 if v else 0)
            assert ImageChops.subtract(changed, mask).getbbox() is None
            record.update(changed=True, outsideMaskChangedPixels=0,
                          changedPixels=changed.histogram()[255], changedBox=list(changed.getbbox()))
        else:
            if args.inspect_only:
                continue
            shutil.copyfile(original_path, OUTPUT / original_path.name)
            assert digest(OUTPUT / original_path.name) == digest(original_path)
            record.update(changed=False, byteIdentical=True)
        with Image.open(OUTPUT / original_path.name) as image:
            assert image.size == (1206, 2622) and image.mode == 'RGB'
        record.update(outputSha256=digest(OUTPUT / original_path.name),
                      bytes=(OUTPUT / original_path.name).stat().st_size)
        records.append(record)
    if args.inspect_only:
        return
    (REVIEW / 'verification.json').write_text(json.dumps({
        'size': [1206, 2622], 'mode': 'RGB', 'editedSlots': [2, 4, 7, 8, 10],
        'method': 'Pillow deterministic masked composite; aspect ratio preserved; original physical island retained',
        'approval': 'User explicitly requested code compositing',
        'files': records,
    }, indent=2) + '\n', encoding='utf-8')
    # Ten images in reading order. This preview is not an upload deliverable.
    thumb_w, thumb_h, label_h, gap = 241, 524, 32, 18
    sheet = Image.new('RGB', (5*(thumb_w+gap)+gap, 2*(thumb_h+label_h+gap)+gap), '#eeeae1')
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(originals):
        x, y = gap+(i%5)*(thumb_w+gap), gap+(i//5)*(thumb_h+label_h+gap)
        label = f'{i+1:02d}  ' + ('UPDATED' if path.name in PAIRS else 'ORIGINAL')
        draw.text((x+5, y+6), label, fill='#123d40')
        thumb = Image.open(OUTPUT/path.name).resize((thumb_w, thumb_h), Image.Resampling.LANCZOS)
        sheet.paste(thumb, (x, y+label_h))
    sheet.save(REVIEW / 'contact-sheet.png')
    # Enlarged header/footer review, preserving the original camera island.
    edges = Image.new('RGB', (1400, 520), '#e9e4da')
    draw = ImageDraw.Draw(edges)
    for i, name in enumerate(PAIRS):
        image = Image.open(OUTPUT/name)
        draw.text((i*280+8, 5), name, fill='#123d40')
        for crop_box, y in [((260, 920, 945, 1140), 30), ((260, 2170, 945, 2400), 220)]:
            crop = image.crop(crop_box)
            crop.thumbnail((270, 220), Image.Resampling.LANCZOS)
            edges.paste(crop, (i*280+5, y))
        draw.text((i*280+8, 335), 'SCREEN ONLY / ORIGINAL BEZEL', fill='#123d40')
    edges.save(REVIEW / 'screen-edge-check.png')
    print('PASS: ten RGB exports; five byte-identical copies; zero changed pixels outside masks.')


if __name__ == '__main__':
    main()
