"""Validate only the five production site pages and their local assets. No deployment."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from urllib.request import urlopen
import hashlib
import json
import re
import subprocess
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--port', type=int, default=4173)
PORT = parser.parse_args().port

ROOT = Path(__file__).resolve().parents[1]
PAGES = ['index.html', 'guide.html', 'support.html', 'changelog.html', 'privacy.html']
BASE = 'https://sengoku-souroku.github.io/sengoku-gojoin-site/'
STORE = 'https://apps.apple.com/jp/app/id6801572125'
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
checks = []


def check(name, ok, detail=''):
    checks.append({'name': name, 'pass': bool(ok), 'detail': detail})


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.nodes, self.ids, self.errors, self.stack, self.text = [], set(), [], [], []
        self.feed(text)
        if self.stack: self.errors.append('Unclosed: '+str(self.stack))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.nodes.append((tag, a))
        if 'id' in a:
            if a['id'] in self.ids: self.errors.append('Duplicate id: '+a['id'])
            self.ids.add(a['id'])
        if tag not in VOID: self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            self.errors.append('Unexpected closing tag: '+tag)
        else: self.stack.pop()

    def handle_data(self, data):
        self.text.append(data)


texts = {p: (ROOT/p).read_text(encoding='utf-8') for p in PAGES}
pages = {p: Page(t) for p, t in texts.items()}
local_urls = set()
for name, page in pages.items():
    check(name+': structure / unique IDs', not page.errors, '; '.join(page.errors))
    check(name+': language / one H1 / main', ('html', {'lang': 'ja'}) in page.nodes
          and sum(t == 'h1' for t, _ in page.nodes) == 1 and 'main' in page.ids)
    check(name+': title / description / viewport', all(any(t == target and (target != 'meta' or a.get('name') == prop)
          for t, a in page.nodes) for target, prop in [('title', ''), ('meta', 'description'), ('meta', 'viewport')]))
    expected = BASE + ('' if name == 'index.html' else name)
    check(name+': canonical', any(t == 'link' and a.get('rel') == 'canonical' and a.get('href') == expected for t, a in page.nodes))
    check(name+': local preview warning is hidden by default', any(t == 'aside' and 'data-preview-notice' in a and 'hidden' in a for t, a in page.nodes))
    bad, images = [], []
    for tag, a in page.nodes:
        refs = [a[k] for k in ('href', 'src') if k in a]
        if 'srcset' in a: refs += [v.strip().split()[0] for v in a['srcset'].split(',')]
        for ref in refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc: continue
            target = unquote(url.path) or name
            path = (ROOT/target).resolve()
            if not path.is_relative_to(ROOT) or not path.is_file(): bad.append(ref)
            elif url.fragment and target.endswith('.html') and (target not in pages or url.fragment not in pages[target].ids): bad.append(ref)
            local_urls.add(target)
        if tag == 'a' and a.get('target') == '_blank' and 'noopener' not in a.get('rel', ''): bad.append('unsafe target: '+a.get('href', ''))
        if tag == 'img': images.append(a)
    check(name+': local links / fragments / assets / new tabs', not bad, str(bad))
    check(name+': images have alt and intrinsic dimensions', all(a.get('alt') and a.get('width') and a.get('height') for a in images))
    check(name+': correct App Store destination', all(a['href'] == STORE for t, a in page.nodes if t == 'a' and 'apps.apple.com' in a.get('href', '')))
    check(name+': shared menu / top anchor / utility / script', all(id in page.ids for id in ['top', 'menu-toggle', 'mobile-navigation'])
          and any(t == 'script' and a.get('src') == 'navigation.js' for t, a in page.nodes)
          and any(t == 'a' and a.get('class') == 'back-to-top' and a.get('aria-label') == 'ページの先頭へ戻る' for t, a in page.nodes))

home = texts['index.html']
roadmap = re.search(r'<section id="roadmap".*?</section>', home, re.S).group()
check('Roadmap: six clearly future cards', roadmap.count('class="roadmap-card"') == 6 and roadmap.count('class="plan-label">検討中') == 6
      and '現在のアプリではご利用いただけません' in roadmap and '提供時期は未定' in roadmap and '変更になる場合があります' in roadmap)
check('Roadmap: no date / version / excluded promises', not any(v in roadmap for v in ['v1.4', 'v2.0', 'iCloud', 'Widget', '自動ルート', '2027']))
for token in ['すべて', '置き換わ', '暗号化されていません', 'iCloud同期', '64MiB', 'フォルダ全体', 'v1.2.0']:
    check('Guide + FAQ constraint: '+token, token in texts['guide.html'] and token in texts['support.html'])
check('Free / premium distinction', '¥800' in home and '買い切り' in home and '無料' in home and '一件の記録をPDF' in home)
backup_section = re.search(r'<section id="new".*?</section>', home, re.S).group()
check('Backup introduction: benefits without invented app screen', '大切な思い出を' in backup_section and '<img' not in backup_section)
check('Gallery: four lazy images', sum(t == 'img' and a.get('loading') == 'lazy' for t, a in pages['index.html'].nodes) == 4)
check('Information order: screens then four categories then backup', home.index('<section id="screens"') < home.index('<section id="features"') < home.index('<section id="new"'))
check('Four benefit categories replace duplicate use cases', home.count('class="feature-card"') == 4 and 'class="usage-list"' not in home
      and all(t in home for t in ['最大10枚', 'お気に入り', '訪れた地域', '行きたい城', '一部プレミアム']))
check('Roadmap: six decorative shared line icons', roadmap.count('class="ui-icon plan-icon"') == 6 and roadmap.count('aria-hidden="true"') == 6)
check('Hero: actual detail screen and natural premium heading', 'class="hero-art hero-screen"' in home and '御城印帳をもっと自由に' in home)

internal_terms = re.compile(r'\b(?:Build|ASC|PASS|FAIL|HOLD|DB|SDK|OTA|Native|JSON|provider|ROADMAP)\b|スキーマ|マイグレーション|トランザクション|ノード|開発構想|実機|検証専用', re.I)
for name, page in pages.items():
    hits = sorted(set(internal_terms.findall(' '.join(page.text))))
    check(name+': no internal terminology in reader copy', not hits, str(hits))
check('Privacy disclosure retained in plain language', all(t in texts['privacy.html'] for t in
      ['Expo', '識別用のランダムな番号', 'アプリの対応バージョン', '更新の配信先', '購入の証明情報', '広告', '現在地を取得しません', '暗号化されていません']))
check('Sharing and entitlement caveats retained', '1GiB' in texts['support.html'] and '購入状態はバックアップに含まれません' in texts['support.html'])

manifest = json.loads((ROOT/'assets/site-v13/image-manifest.json').read_text(encoding='utf-8'))
for row in manifest:
    for role in ('source', 'output'):
        check('Asset integrity: '+row[role], hashlib.sha256((ROOT/row[role]).read_bytes()).hexdigest() == row[role+'Sha256'])
    if '/hero-' not in row['output']:
        check('Shared screen canvas: '+row['output'], row.get('fit') == 'contain' and row.get('canvas') == [720, 1565]
              and row['dimensions'] in [[360, 782], [720, 1565]])

css = (ROOT/'style.css').read_text(encoding='utf-8')
check('CSS: balanced blocks / responsive / reduced motion / focus', css.count('{') == css.count('}') and all(t in css for t in ['max-width:759px', 'max-width:479px', 'prefers-reduced-motion', ':focus-visible', 'min-height:44px']))
check('Reflow: no viewport restriction / no horizontal masking', all(t not in ''.join(texts.values()) for t in ['user-scalable=no', 'maximum-scale=1']) and 'overflow-x:hidden' not in css)
check('Narrow screen counters do not wrap', 'flex:0 0 2ch' in css and 'white-space:nowrap' in css)
check('Shared UI geometry: sticky header / image contain / border / fixed TOP overlay', all(t in css for t in
      ['position:sticky', 'var(--header-height)', 'aspect-ratio:720/1565', 'object-fit:contain', '--card-border:', '--top-control-height:52px'])
      and 'border-top:3px' not in css)
# Regression (2d978b4): the TOP gutter narrowed .page-surface to 100% - 56px below 1280px (393px -> 337px).
top_rule = css.split('.back-to-top {', 1)[1].split('}', 1)[0]
check('Layout regression: TOP control is fixed and reserves no layout width',
      'position:fixed' in top_rule and 'utility-space' not in css and not re.search(r'\.page-surface\s*\{[^}]*width', css)
      and not re.search(r'width:\s*calc\(100%\s*-\s*(56px|var\(--top)', css))
check('Layout regression: footer keeps clear space beneath the TOP control',
      re.search(r'\.site-footer \{\s*padding-bottom:calc\(var\(--top-control-height\) \+ var\(--top-control-offset\) \+ \d+px\);', css) is not None)
check('Layout regression: html/body overflow is not clipped to hide horizontal scroll',
      not re.search(r'(html|body)[^{]*\{[^}]*overflow(-x)?:\s*(hidden|clip)', css) and 'overflow-x:clip' not in css)
layout_file = ROOT/'docs/v1.3-site/layout-verification.json'
layout = json.loads(layout_file.read_text(encoding='utf-8')) if layout_file.exists() else {}
check('Rendered layout: 5 pages x 320/375/393/430/820/1440 all PASS for the current style.css',
      layout.get('total', 0) > 0 and layout.get('passed') == layout.get('total')
      and layout.get('viewports') == [320, 375, 393, 430, 820, 1440]
      and layout.get('cssSha256') == hashlib.sha256((ROOT/'style.css').read_bytes()).hexdigest(),
      f"{layout.get('passed')}/{layout.get('total')}; run node scripts/verify-site-layout.cjs --port {PORT}")
check('Gallery reflow: two columns on phones, one only below 360px', '@media(max-width:359px)' in css
      and '.screen-grid { grid-template-columns:minmax(0,1fr); }' in css.split('@media(max-width:359px)')[1]
      and '.screen-grid' not in css.split('@media(max-width:479px)')[-1].split('.hero-screen')[0])


def luminance(s):
    values = [int(s[i:i+2], 16)/255 for i in (1, 3, 5)]
    values = [v/12.92 if v <= .04045 else ((v+.055)/1.055)**2.4 for v in values]
    return sum(v*w for v, w in zip(values, [.2126, .7152, .0722]))


for label, fg, bg in [('body', '#20342d', '#fffdf8'), ('muted', '#59665e', '#fffdf8'), ('links', '#853d2c', '#fffdf8'),
                       ('dark section', '#ecf0e8', '#204c40'), ('roadmap label', '#755426', '#fbf8ef'),
                       ('sequence numbers', '#86642c', '#fffdf8'), ('preview notice', '#493913', '#fff1cb')]:
    ratio = (max(luminance(fg), luminance(bg))+.05)/(min(luminance(fg), luminance(bg))+.05)
    check('Text contrast: '+label, ratio >= 4.5, f'{ratio:.2f}:1')

js = """const fs=require('fs'), vm=require('vm'), assert=require('assert');
const code=fs.readFileSync('preview.js','utf8');
for (const host of ['localhost','127.0.0.1','::1','[::1]','sengoku-souroku.github.io']) {
 const notice={hidden:true};vm.runInNewContext(code,{window:{location:{hostname:host}},document:{querySelectorAll:()=>[notice]}});
 assert.equal(notice.hidden,host==='sengoku-souroku.github.io');
}console.log('5 host cases PASS');"""
result = subprocess.run(['node', '-e', js], cwd=ROOT, capture_output=True, text=True)
check('Preview script: loopback only, production hidden', result.returncode == 0, (result.stdout+result.stderr).strip())

# Exercise the running local server; external account/browser state is never accessed.
failures = []
for path in sorted(local_urls | set(PAGES)):
    try:
        with urlopen(f'http://127.0.0.1:{PORT}/'+path, timeout=10) as response:
            if response.status != 200: failures.append(path)
    except Exception as e: failures.append(path+': '+str(e))
check('Local HTTP: all linked pages / assets', not failures, f'{len(local_urls | set(PAGES))} resources; '+str(failures))
with urlopen(f'http://127.0.0.1:{PORT}/assets/site-v13/entry-720.webp', timeout=10) as response:
    check('Local preview: WebP opens as an image, not a download', response.headers.get_content_type() == 'image/webp')

result = {'scope':'Static local website only; does not certify Safari/VoiceOver or app acceptance',
          'passed':sum(c['pass'] for c in checks), 'total':len(checks), 'checks':checks}
out = ROOT/'docs/v1.3-site/verification.json'
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(f"{result['passed']}/{result['total']} checks PASS")
for c in checks:
    if not c['pass']: print('FAIL', c['name'], c['detail'])
raise SystemExit(0 if result['passed'] == result['total'] else 1)
