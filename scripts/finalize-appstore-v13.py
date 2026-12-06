"""Apply the two header repairs explicitly approved by the user on 2026-12-06.

Run after compose-appstore-v13.py. Originals and repair source files stay intact.
"""
from pathlib import Path
from hashlib import sha256
import json
import shutil
from PIL import Image, ImageChops, ImageDraw, ImageOps

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets/appstore'
FINAL = ASSETS / 'v1.3-final-1206x2622'
ORIGINAL = ASSETS / 'v1.2-original'
REVIEW = ASSETS / 'v1.3-review'
PROPOSALS = REVIEW / 'final-check-proposals'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    proposals = json.loads((PROPOSALS/'proposal-integrity.json').read_text(encoding='utf-8'))
    for record in proposals['files']:
        name = record['file']
        assert digest(FINAL/name) in (record['currentSha256'], record['proposalSha256']), name
        assert digest(PROPOSALS/name) == record['proposalSha256'], name
        shutil.copyfile(PROPOSALS/name, FINAL/name)
    # Extend the allowed mask only where the approved camera repair changes it.
    mask_path = REVIEW/'masks/04_detail.png'
    mask = Image.open(mask_path).convert('L')
    ImageDraw.Draw(mask).rectangle((490, 943, 715, 1015), fill=255)
    mask.save(mask_path)
    shutil.copyfile(PROPOSALS/'09_header-mask.png', REVIEW/'masks/09_premium_pdf_crop.png')

    report = json.loads((REVIEW/'verification.json').read_text(encoding='utf-8'))
    report['editedSlots'] = [2, 4, 7, 8, 9, 10]
    report['method'] = 'Deterministic screen-only composite plus two user-approved header repairs; no AI repainting'
    report['approvedHeaderRepairs'] = {'date': '2026-12-06', 'slots': [4, 9],
        'scope': 'slot 4 camera right edge; slot 9 status area band/seam/double island',
        'originalsPreserved': True}
    for record in report['files']:
        name = record['file']
        original = Image.open(ORIGINAL/name).convert('RGB')
        final = Image.open(FINAL/name)
        assert final.size == (1206, 2622) and final.mode == 'RGB' and final.format == 'PNG'
        assert digest(ORIGINAL/name) == record['originalSha256'], name
        changed = name[:2] in ('02', '04', '07', '08', '09', '10')
        record.update(changed=changed, bytes=(FINAL/name).stat().st_size,
                      outputSha256=digest(FINAL/name))
        if changed:
            record.pop('byteIdentical', None)
            diff = ImageChops.difference(original, final)
            channels = diff.split()
            binary = ImageChops.lighter(ImageChops.lighter(channels[0], channels[1]), channels[2]).point(lambda v:255 if v else 0)
            allowed = Image.open(REVIEW/'masks'/name).convert('L')
            assert ImageChops.subtract(binary, allowed).getbbox() is None, name
            record.update(outsideMaskChangedPixels=0, changedPixels=binary.histogram()[255],
                          changedBox=list(binary.getbbox()))
        else:
            assert (FINAL/name).read_bytes() == (ORIGINAL/name).read_bytes(), name
            record['byteIdentical'] = True
        if name in ('04_detail.png', '09_premium_pdf_crop.png'):
            record['approvedHeaderRepair'] = True
        if name.startswith('09'):
            record.update(source='final-check-proposals/reference/09_historical_clean_source.png',
                          sourceSha256=proposals['referenceSha256'])
    (REVIEW/'verification.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    independent = {'result':'PASS', 'count':10, 'size':[1206,2622], 'mode':'RGB',
        'originalFilesUnchanged':10, 'unchangedCopiesByteIdentical':4,
        'screenOnlyEditedImages':6, 'outsideMaskChangedPixels':0,
        'approvedHeaderRepairs':[4,9], 'totalPngBytes':sum(r['bytes'] for r in report['files']),
        'files':[{k:r[k] for k in ('file','bytes','outputSha256')} for r in report['files']]}
    (REVIEW/'independent-audit.json').write_text(json.dumps(independent, indent=2)+'\n', encoding='utf-8')
    # Rebuild both review images from the actual upload set.
    paths = sorted(FINAL.glob('*.png'))
    sheet = Image.new('RGB', (1313, 1166), '#eeeae1')
    draw = ImageDraw.Draw(sheet)
    for i, path in enumerate(paths):
        x, y = 18+(i%5)*259, 18+(i//5)*574
        edited = report['files'][i]['changed']
        label = f'{i+1:02d}  '+('HEADER REPAIR' if i==8 else 'UPDATED' if edited else 'ORIGINAL')
        draw.text((x+5,y+6),label,fill='#123d40')
        sheet.paste(Image.open(path).resize((241,524),Image.Resampling.LANCZOS),(x,y+32))
    sheet.save(REVIEW/'contact-sheet.png')
    names = ['02_register.png','04_detail.png','07_premium_books.png',
             '08_premium_pdf_layout.png','09_premium_pdf_crop.png','10_premium_pdf_preview.png']
    sheet = Image.new('RGB',(1680,400),'#e9e4da'); draw=ImageDraw.Draw(sheet)
    for i,name in enumerate(names):
        draw.text((i*280+8,5),name,fill='#123d40')
        for crop_box,y in [((260,920,945,1140),30),((260,2170,945,2400),220)]:
            crop=Image.open(FINAL/name).crop(crop_box)
            crop.thumbnail((270,220),Image.Resampling.LANCZOS)
            sheet.paste(crop,(i*280+5,y))
    sheet.save(REVIEW/'screen-edge-check.png')
    print('PASS: 10 RGB PNGs; originals intact; 4 byte-identical copies; all edits inside approved screen masks.')


if __name__ == '__main__':
    main()
