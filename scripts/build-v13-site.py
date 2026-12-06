"""Build the static, post-release v1.3 site. Does not deploy or call ASC.

Requires Pillow only for local image optimization. Archived source images stay intact.
HTML copy is maintained here; style.css is maintained directly.
"""
from pathlib import Path
from html import escape
from PIL import Image, ImageDraw, ImageOps
import hashlib, json

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'assets/site-v13'
BASE = 'https://sengoku-souroku.github.io/sengoku-gojoin-site/'
STORE = 'https://apps.apple.com/jp/app/id6801572125'
BADGE = 'assets/Download_on_the_App_Store_Badge_JP_RGB_blk_100317.svg'


def assets():
    SITE.mkdir(parents=True, exist_ok=True)
    records = []
    inputs = [
        ('entry', ROOT/'assets/appstore/v1.3-screen-sources/extracted/website_assets/v13_entry.webp'),
        ('detail', ROOT/'assets/appstore/v1.3-screen-sources/extracted/website_assets/v13_detail.webp'),
        ('pdf', ROOT/'assets/appstore/v1.3-screen-sources/extracted/website_assets/v13_pdf_settings.webp'),
        ('map', ROOT/'assets/appstore/v1.2-original/06_castle_map.png'),
    ]
    for name, source in inputs:
        with Image.open(source) as original:
            im = original.convert('RGB')
            crop = None
            if name == 'map':
                # Screen pixels from the existing map poster, excluding its copy/artwork.
                # Full-resolution source. Remove mockup hardware, retain the app screen.
                crop = [281, 961, 927, 2320]
                im = im.crop(crop).convert('RGBA')
                mask = Image.new('L', im.size, 0)
                ImageDraw.Draw(mask).rounded_rectangle((2, 2, im.width-3, im.height-3), radius=108, fill=255)
                im.putalpha(mask)
            # Shared canvas: contain without stretching or cropping useful screen content.
            contained = ImageOps.contain(im, (720, 1565), Image.Resampling.LANCZOS)
            canvas = Image.new('RGB', (720, 1565), 'white')
            at = ((720-contained.width)//2, (1565-contained.height)//2)
            canvas.paste(contained, at, contained if contained.mode == 'RGBA' else None)
            for width in (360, 720):
                scaled = canvas.resize((width, round(1565*width/720)), Image.Resampling.LANCZOS)
                target = SITE/f'{name}-{width}.webp'
                scaled.save(target, 'WEBP', quality=88, method=6)
                row = record(source, target, scaled.size)
                if crop: row['crop'] = crop
                row['fit'] = 'contain'; row['canvas'] = [720, 1565]
                if crop: row['hardwareCornerMaskRadius'] = 108
                records.append(row)
    source = ROOT/'assets/appstore/v1.2-original/01_castle_collection.png'
    with Image.open(source) as original:
        # Existing artwork + actual home screen. No new or invented app UI.
        crop = original.convert('RGB').crop((215, 885, 1115, 2430))
        for width in (480, 800):
            im = crop.resize((width, round(crop.height*width/crop.width)), Image.Resampling.LANCZOS)
            target = SITE/f'hero-{width}.webp'; im.save(target, 'WEBP', quality=88, method=6)
            row = record(source, target, im.size); row['crop'] = [215, 885, 1115, 2430]; records.append(row)
    (SITE/'image-manifest.json').write_text(json.dumps(records, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def record(source, target, size):
    return {'source':source.relative_to(ROOT).as_posix(), 'output':target.relative_to(ROOT).as_posix(),
            'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'outputSha256':hashlib.sha256(target.read_bytes()).hexdigest(), 'dimensions':list(size), 'bytes':target.stat().st_size}


def badge():
    return f'<a class="app-store-badge" href="{STORE}" target="_blank" rel="noopener noreferrer"><img src="{BADGE}" alt="App Storeでダウンロード（新しいタブ）" width="132" height="44"></a>'


def header(page):
    current = lambda p: ' aria-current="page"' if p == page else ''
    links = f'''<a href="index.html#features">楽しみ方</a><a href="index.html#screens">アプリ画面</a><a href="index.html#premium">料金</a><a href="index.html#roadmap">これから</a><a href="guide.html"{current('guide')}>使い方</a><a href="support.html"{current('support')}>よくある質問</a>'''
    return f'''<a class="skip-link" href="#main">本文へ移動</a>
<div id="top" class="top-anchor" tabindex="-1"></div>
<aside class="preview-notice" data-preview-notice hidden>公開前の確認用ページです。</aside>
<header class="site-header"><div class="shell header-inner">
<a class="brand-link" href="index.html" aria-label="戦国創録 御城印帳 ホーム"><span class="brand-mark">戦国創録</span><span class="brand-name">御城印帳</span></a>
<nav class="header-nav desktop-nav" aria-label="メインナビゲーション">{links}<a class="header-store" href="{STORE}" target="_blank" rel="noopener noreferrer">App Store<span class="sr-only">（新しいタブ）</span></a></nav>
<details class="mobile-menu"><summary id="menu-toggle" aria-controls="mobile-navigation"><svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M4 6h16M4 12h16M4 18h16"/></svg><span>メニュー</span></summary><nav id="mobile-navigation" class="header-nav" aria-label="モバイルナビゲーション">{links}<a class="header-store" href="{STORE}" target="_blank" rel="noopener noreferrer">App Store<span class="sr-only">（新しいタブ）</span></a></nav></details>
</div></header>'''


def footer():
    return f'''<footer class="site-footer"><div class="shell footer-inner"><div><p class="footer-brand">戦国創録 御城印帳</p><p>御城印と、城巡りの思い出を一冊に。</p></div>
<nav class="footer-nav" aria-label="フッターナビゲーション"><a href="index.html">ホーム</a><a href="guide.html">使い方</a><a href="support.html">よくある質問</a><a href="changelog.html">更新履歴</a><a href="privacy.html">プライバシー</a><a href="{STORE}" target="_blank" rel="noopener noreferrer">App Store</a></nav>
<p class="disclaimer">本アプリは非公式アプリです。公益財団法人日本城郭協会、各城郭・自治体等の公式アプリではありません。日本100名城・続日本100名城の名称・番号は公開情報を参照しています。訪問時の最新情報は施設の公式案内をご確認ください。</p>
<p class="trademark">Apple and the Apple logo are trademarks of Apple Inc. App Store is a service mark of Apple Inc.</p></div></footer>'''


def page(name, title, description, body, active=''):
    url = BASE + ('' if name == 'index.html' else name)
    html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><link rel="canonical" href="{url}">
<meta name="apple-itunes-app" content="app-id=6801572125"><meta property="og:type" content="website"><meta property="og:locale" content="ja_JP">
<meta property="og:site_name" content="戦国創録 御城印帳"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/screens/home.jpg"><meta name="twitter:card" content="summary"><link rel="stylesheet" href="style.css"><script src="preview.js" defer></script><script src="navigation.js" defer></script></head>
<body>{header(active)}<div class="page-surface">{body}{footer()}</div><a class="back-to-top" href="#top" aria-label="ページの先頭へ戻る" hidden><svg class="ui-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="m5 14 7-7 7 7"/></svg><span aria-hidden="true">TOP</span></a><noscript><a class="no-js-top" href="#top">ページの先頭へ戻る</a></noscript></body></html>\n'''
    (ROOT/name).write_text(html, encoding='utf-8')


def shot(name, title, text, alt):
    return f'''<figure class="screen-card"><a class="screen-image" href="assets/site-v13/{name}-720.webp" target="_blank" rel="noopener noreferrer" aria-label="{title}の画面を大きく見る（新しいタブ）"><img src="assets/site-v13/{name}-360.webp" srcset="assets/site-v13/{name}-360.webp 360w, assets/site-v13/{name}-720.webp 720w" sizes="(max-width: 479px) 225px, (max-width: 999px) 32vw, 225px" width="360" height="782" loading="lazy" decoding="async" alt="{alt}"></a><figcaption><h3>{title}</h3><p>{text}</p><a class="text-link" href="assets/site-v13/{name}-720.webp" target="_blank" rel="noopener noreferrer">画面を大きく見る<span class="sr-only">：{title}（新しいタブ）</span></a></figcaption></figure>'''


def document(title, subtitle, body):
    return f'<main id="main" class="shell page-main"><article class="document"><header class="document-header"><p class="eyebrow">使い方とご案内</p><h1>{title}</h1><p class="lead">{subtitle}</p></header>{body}</article></main>'


def faq(q, a):
    return f'<details class="faq-item"><summary>{q}</summary><div class="faq-answer">{a}</div></details>'


def home():
    features = [
        ('集めた御城印を、一冊に', '御城印を写真に残して、名前や訪問日、ひと言メモを添える。見返すと、あの日の城巡りを思い出せます。', '無料'),
        ('お城の風景も一緒に', '天守の眺めや石垣、旅先で見つけた案内板も。1件の記録に最大10枚の写真をまとめられます。', '無料'),
        ('地図から次のお城へ', '日本100名城・続日本100名城の200城を地図で探せます。お城の紹介を読んで、次の行き先の参考に。', '無料'),
        ('気になるお城を忘れずに', '「行きたい城」に残して、次の旅の候補に。お気に入りの御城印の記録も、後から探しやすくなります。', '無料'),
        ('城巡りの足あとを眺める', 'これまでに集めた御城印や、訪れた都道府県をひと目で。少しずつ増えていく記録を楽しめます。', '無料'),
        ('思い出をバックアップ', '大切な記録と写真をまとめて保存。機種変更のときも、保存したバックアップから引き継げます。', '無料'),
        ('テーマごとに、御城印帳を', '地域別、旅行別、お気に入りだけの一冊。複数の御城印帳で、自分らしくコレクションを整理できます。', 'プレミアム'),
        ('一件の記録をPDFに', '好きな写真や背景を選び、訪問の記録をPDFに。保存したり印刷したり、旅の思い出を手元で楽しめます。', 'プレミアム'),
    ]
    cards = ''.join(f'<article class="feature-card"><div class="card-top"><span class="card-number">{i:02}</span><span class="tag {"premium" if label == "プレミアム" else ""}">{label}</span></div><h3>{title}</h3><p>{text}</p></article>' for i, (title, text, label) in enumerate(features, 1))
    plans = [
        ('城巡りカレンダー', '次の登城予定も、これまでの訪問もカレンダーで。日付から旅の計画や思い出を見返せるように。'),
        ('登城タイムライン', '訪れたお城と御城印の記録を、日付順・年ごとに。これまでの城巡りを続けて眺められるように。'),
        ('地図機能の強化', '訪れた城や行きたい城、地域ごとの巡り具合を、もっと見やすく。地図から次の旅を考える楽しみを。'),
        ('城巡り旅ノート', '一度の旅行で巡ったお城、写真、メモをひとまとめに。旅の流れごと残せるノートを。'),
        ('写真タイムライン', '御城印やお城の写真を、時の流れに沿って見返す。写真から旅を振り返る楽しみを。'),
        ('城巡りの達成記録', '巡った城の数や地域ごとの達成を、もっと楽しめるように。記念のPDFや、訪れた城をまとめた地図も。'),
    ]
    roadmap = ''.join(f'<article class="roadmap-card"><span class="plan-label">検討中</span><h3>{title}</h3><p>{text}</p></article>' for title, text in plans)
    gallery = (shot('entry', '写真とひと言を残す', '御城印に、訪問日や旅のメモを添えて。', '御城印の登録画面。写真、御城印名、メモ、お気に入りを入力できます。')
               + shot('detail', 'あの日の記録を開く', '御城印もお城の写真も、一緒に見返せます。', '御城印の詳細画面。御城印とお城の写真、訪問の記録をまとめて表示しています。')
               + shot('map', '次はどのお城へ？', '地図を眺めながら、気になるお城を探せます。', '城マップ。日本100名城・続日本100名城のお城が地図に表示されています。')
               + shot('pdf', '旅の記録をPDFに', '写真の並べ方や背景を、自分好みに。', 'PDF作成画面。用紙や写真の並べ方、背景を選べます。'))
    body = f'''<main id="main">
<section class="hero"><div class="shell hero-layout"><div class="hero-copy">
<p class="eyebrow">御城印を集める、城を巡る。</p><p class="hero-brand">戦国創録 御城印帳</p>
<h1>一枚の御城印に、<br><span>ひとつの物語。</span></h1>
<p class="hero-lead">訪れたお城、旅先で出会った風景、<br class="desktop-break">手に入れた御城印。<br>大切な城巡りの思い出を、あなたのiPhoneに。</p>
<div class="actions">{badge()}<a class="button secondary" href="#features">楽しみ方を見る <span aria-hidden="true">↓</span></a></div>
<p class="hero-meta">iPhone専用・iOS 15.1以降<br>無料で始められます。一部機能は買い切りのプレミアム。</p></div>
<figure class="hero-art"><img src="assets/site-v13/hero-480.webp" srcset="assets/site-v13/hero-480.webp 480w, assets/site-v13/hero-800.webp 800w" sizes="(max-width: 759px) 80vw, 440px" width="800" height="1373" alt="御城印帳のホーム画面。集めた御城印や訪れた地域を確認できます。" fetchpriority="high"><figcaption>集めた御城印を、いつでも手元に。</figcaption></figure></div></section>
<section id="new" class="new-section"><div class="shell"><div class="new-layout"><div>
<p class="eyebrow">v1.3の新機能 <span class="tag light-tag">無料</span></p><h2>大切な思い出を、<br>これからも。</h2>
<p>集めた御城印も、お城の写真も、旅のメモも。<br>まとめてバックアップして、大切に保管できます。<br>新しいiPhoneへの引き継ぎにも役立ちます。</p>
<a class="button light" href="guide.html#backup">バックアップの使い方 <span aria-hidden="true">→</span></a></div>
<div class="format-panel"><p class="format-caption">思い出を残すための3つのポイント</p>
<div class="file-row"><span class="file-mark" aria-hidden="true">1</span><div><strong>記録と写真をまとめて</strong><span>御城印帳や「行きたい城」も保存。</span></div></div>
<div class="file-row"><span class="file-mark" aria-hidden="true">2</span><div><strong>好きな保存先に保管</strong><span>iCloud Driveや「このiPhone内」へ。</span></div></div>
<div class="file-row"><span class="file-mark" aria-hidden="true">3</span><div><strong>機種変更でも引き継ぐ</strong><span>新しいiPhoneでバックアップから復元。</span></div></div>
<p>保存はご自身で行います。自動同期ではありません。</p></div></div>
<p class="backup-warning">復元すると、現在の記録や写真がすべてバックアップの内容に置き換わります。残したい記録は先に保存してください。<a href="guide.html#backup">保管と復元の注意点を見る</a></p></div></section>
<section id="features" class="section shell"><header class="section-heading"><p class="eyebrow">御城印帳の楽しみ方</p><h2>集める楽しさを、<br class="mobile-break">見返す楽しさに。</h2><p>御城印の整理から、次の城巡りの行き先探しまで。</p></header><div class="feature-grid">{cards}</div></section>
<section id="screens" class="section tinted"><div class="shell"><header class="section-heading"><p class="eyebrow">アプリ画面</p><h2>写真から始まる、<br class="mobile-break">かんたんな記録。</h2><p>撮っておいた御城印を選び、名前やメモを添えてみましょう。</p></header><div class="screen-grid">{gallery}</div><p class="small-note">画面の見た目は、お使いのiPhoneやアプリのバージョンなどにより異なる場合があります。</p></div></section>
<section class="section shell"><div class="usage-layout"><header class="section-heading"><p class="eyebrow">こんなときに</p><h2>あなたらしい<br>城巡りの記録に。</h2><p>いつもの収集にも、旅の振り返りにも。</p></header><ol class="usage-list">
<li><span>01</span><div><h3>集めた御城印を整理したい</h3><p>写真と名前を残しておけば、検索やお気に入りから見つけやすくなります。</p></div></li>
<li><span>02</span><div><h3>旅の思い出を見返したい</h3><p>訪問日やメモと一緒に、お城の風景や御城印を振り返れます。</p></div></li>
<li><span>03</span><div><h3>次に訪れるお城を探したい</h3><p>城マップで気になったお城を「行きたい城」に。次のお出かけの候補を残せます。</p></div></li>
<li><span>04</span><div><h3>記録を印刷して楽しみたい</h3><p>プレミアムなら、一件の記録を写真付きのPDFに。紙に印刷して楽しむこともできます。</p></div></li>
<li><span>05</span><div><h3>大切な記録を保管したい</h3><p>バックアップをiPhone以外にも残して、故障や機種変更に備えられます。</p></div></li></ol></div></section>
<section id="premium" class="section tinted"><div class="shell"><header class="section-heading"><p class="eyebrow">無料とプレミアム</p><h2>ふだんの記録は無料で。<br>もっと楽しむなら、プレミアム。</h2><p>プレミアムは一度の購入で利用できます。月額・年額の支払いはありません。</p></header>
<div class="pricing-grid"><article class="price-card"><p class="eyebrow">まずは気軽に</p><h3>いつもの城巡りを記録</h3><p class="price">無料</p><ul><li>御城印と写真を登録・整理</li><li>基本の御城印帳でコレクションを管理</li><li>城情報・地図・行きたい城・お気に入り</li><li>記録と写真のバックアップ・復元</li></ul></article>
<article class="price-card premium-card"><p class="eyebrow">プレミアム</p><h3>帳を分ける・PDFで残す</h3><p class="price">¥800 <span>買い切り</span></p><ul><li>テーマに合わせて御城印帳を使い分け</li><li>一件の記録を、写真最大10枚のPDFに</li><li>A4・A5の用紙と、4つの写真の並べ方</li><li>5つの背景や、PDF用の写真調整</li></ul><p class="small-note">日本のApp Storeでの価格です。購入前にストアの表示をご確認ください。以前の購入は、同じApple Accountで「購入を復元」から確認できます。</p></article></div></div></section>
<section id="roadmap" class="section shell"><header class="section-heading"><p class="eyebrow">今後の機能追加予定</p><h2>これからの御城印帳</h2><p>旅の計画も、帰ってからの振り返りも。<br>城巡りの楽しみが広がる、こんな機能を考えています。</p></header>
<p class="roadmap-intro">以下は追加を検討している機能です。<strong>現在のアプリではご利用いただけません。</strong></p><div class="roadmap-grid">{roadmap}</div><p class="roadmap-note">提供時期は未定です。掲載している内容は変更になる場合があります。</p></section>
<section class="section tinted"><div class="shell information-grid"><article><p class="eyebrow">はじめての方へ</p><h2>まずは一枚、<br>登録してみませんか。</h2><p>写真の登録からバックアップまで、使い方を順番にご案内します。</p><div class="actions"><a class="button secondary" href="guide.html">使い方を見る</a><a class="text-link" href="support.html">よくある質問・お問い合わせ →</a></div></article>
<article class="update-card"><p class="eyebrow">v1.3で新しくなりました</p><h3>思い出を保存しやすく</h3><ul><li>記録と写真をバックアップ・復元</li><li>アプリ内でも使い方を確認</li><li>戻るボタンとお気に入りを見やすく</li><li>一覧に戻ったときの表示をなめらかに</li></ul><a class="text-link" href="changelog.html">これまでの更新を見る →</a></article></div></section>
<section class="final-cta shell"><p class="eyebrow">戦国創録 御城印帳</p><h2>次の城巡りを、<br>御城印帳と一緒に。</h2>{badge()}<p>アカウント登録不要。無料で始められます。</p></section>
</main>'''
    page('index.html', '戦国創録 御城印帳 | 一枚の御城印に、ひとつの物語。', '集めた御城印やお城の写真、旅のメモをiPhoneに。城マップで次の行き先を探し、PDFやバックアップで大切な思い出を残せます。無料で始められる御城印帳アプリ。', body)


def guide():
    body = '''<nav class="toc" aria-label="使い方の目次"><strong>目次</strong><a href="#record">御城印と写真</a><a href="#browse">記録を見返す・城を探す</a><a href="#premium">御城印帳とPDF</a><a href="#backup">バックアップ・復元</a><a href="#transfer">機種変更</a></nav>
<section id="record"><h2>01　御城印を登録する</h2><ol><li>「御城印」タブから「御城印を登録」を開きます。</li><li>御城印の写真を選び、御城印名を入力します。写真は少なくとも1枚必要です。</li><li>お城や訪問日、メモなどを添えて登録します。</li></ol><p>写真は1件につき最大10枚。御城印だけでなく、お城や案内板の写真も一緒に残せます。写真にひと言説明を付けたり、表紙になる代表写真を選んだりできます。</p><p>後から直したいときは、記録を開いて「編集」へ。変更した内容は「更新」で保存します。「キャンセル」を押すと、変更を保存せずに戻れます。</p></section>
<section id="browse"><h2>02　記録を見返す・お城を探す</h2><p>「御城印」タブでは、名前やメモの言葉で検索できます。都道府県やお気に入りで絞り込むと、見たい記録を探しやすくなります。「画像」タブなら写真から選べます。</p><p>ホームでは、集めた御城印の数や訪れた地域を確認できます。「地図」タブでは、日本100名城・続日本100名城の200城を地図や一覧で探せます。気になったお城は「行きたい城」に残して、次の旅の参考にどうぞ。</p></section>
<section id="premium"><h2>03　帳を使い分ける・PDFで残す</h2><p>無料でも、基本の御城印帳に記録をまとめられます。買い切りのプレミアムでは、地域や旅ごとに御城印帳を分けて楽しめます。</p><h3>写真付きのPDFを作る</h3><p>プレミアムでは、一件の記録をPDFにできます。記録を開いて「PDFを作成」を押し、使いたい写真や並べ方、背景を選びます。用紙はA4・A5、写真は最大10枚。見本で確認してから、印刷や共有画面で保存します。</p><p>PDFに使う写真の順番や切り取り、回転を変えても、元の写真や記録は変わりません。</p><h3>以前購入したプレミアムを使う</h3><p>同じApple Accountで、設定 →「プレミアム機能」→「購入を復元」を押します。これは購入の確認です。御城印の記録や写真を戻す操作とは別になります。</p></section>
<section id="backup"><h2 id="backup-v13">04　大切な記録をバックアップする</h2><p>バックアップ・復元はv1.3.0以降で無料で使えます。御城印の記録、写真、御城印帳、「行きたい城」をまとめて保存できます。</p>
<h3>バックアップを作成する</h3><ol><li>設定 →「バックアップ / 復元」→「バックアップを作成」を押します。</li><li>「ファイル」の画面で、iCloud Driveや「このiPhone内」などの保存先を選びます。</li><li>アプリを開いたまま完了を待ち、「ファイル」で保存されたことを確認します。iCloud Driveでは、アップロードの完了も確認してください。</li></ol><p>保存する量に合わせて、一つのファイル（.sgbk）か、複数のファイルが入ったフォルダになります。形式を先に選ぶ必要はありません。<strong>フォルダで保存された場合は、中のファイル一式をまとめて保管・移動してください。</strong></p><p>AirDropなどで一つのファイルを共有したいときは、「共有・AirDropを使う」→「単一ファイルを作成して共有」を使えます。大きすぎて共有できないときは、通常の「バックアップを作成」を選んでください。</p>
<h3>保存したバックアップから戻す</h3><ol><li>いまの記録も残したい場合は、先に別の保存先へバックアップします。</li><li>一つのファイルなら「バックアップファイルを選ぶ」、フォルダなら「バックアップフォルダを選ぶ」を押し、保存したものを選びます。</li><li>画面に表示される件数や作成日時、空き容量の案内を確認します。引き継げない「行きたい城」がある場合も、ここで案内されます。</li><li>内容を確認して「すべて置き換えて復元」を押し、完了を待ちます。</li></ol><p class="notice"><strong>現在の記録や写真は、すべてバックアップの内容に置き換わります。</strong>一部だけを追加したり、二つの記録をまとめたりすることはできません。復元前の状態に戻したいときは、その状態を保存した別のバックアップが必要です。</p>
<h3>安心して保管するために</h3><ul><li>保存はご自身で行います。自動バックアップやiCloud同期ではありません。</li><li>バックアップは暗号化されていません。ファイルを入手した人が写真やメモを読める可能性があるため、保存先や共有する相手に気を付けてください。</li><li>iPhoneの故障や紛失にも備えるなら、iPhoneの中だけでなく、iCloud Driveやパソコンなどにも保管してください。</li><li>写真1枚が64MiB（約67MB）を超えると、バックアップ全体を作成できません。その写真を黙って省いて保存することはありません。メモや記録の量にも上限があります。</li><li>端末と保存先の両方に空き容量が必要です。画面に出る必要量は目安なので、余裕を持って空けておいてください。保存できる総容量は、端末や保存先などによって変わります。</li><li>保存先から読み込めない場合は、バックアップのフォルダ全体を「このiPhone内」へコピーして、選び直してください。</li><li>途中で中止したバックアップは、未完成のフォルダが残ることがあります。今回作りかけたものと確認できた場合だけ、「ファイル」で削除してください。完成したバックアップや、その外側のフォルダは消さないでください。</li></ul><p>購入状態はバックアップに含まれません。プレミアムの購入確認は「購入を復元」から行います。<a href="support.html#backup">保存・復元で困ったときはこちら</a>。</p></section>
<section id="transfer"><h2>05　新しいiPhoneに引き継ぐ</h2><ol><li>元のiPhoneでアプリを削除せず、v1.3.0以降へ更新します。v1.2.0以前には、このバックアップ機能がありません。</li><li>元のiPhoneでバックアップを作成し、新しいiPhoneでも開ける保存先に保管します。フォルダの場合は一式まとめて移します。</li><li>新しいiPhoneにも御城印帳を入れ、保存したバックアップを選んで復元します。新しいiPhone側に残したい記録があるときは、先に別に保存してください。</li><li>記録と写真が戻ったことを確認するまで、元のiPhoneのアプリやバックアップは消さずに残してください。</li></ol><p>バックアップを作る前にアプリを削除したり、端末が使えなくなったりすると、そこから新たにバックアップを作ることはできません。<a href="support.html">よくある質問・お問い合わせ</a>もご確認ください。</p></section>'''
    page('guide.html', '使い方 | 戦国創録 御城印帳', '御城印と写真の登録、記録の見返し方、PDFの作り方、バックアップと機種変更の手順をご案内します。', document('御城印帳の使い方', 'まずは一枚の御城印から。写真を選んで、旅の記録を残してみましょう。', body), 'guide')


def support():
    backups = [
        ('バックアップはどうやって作りますか？', '<p>設定 →「バックアップ / 復元」→「バックアップを作成」を押し、保存先を選びます。記録と写真の量に合わせて、一つのファイルか、複数ファイルの入ったフォルダになります。アプリを開いたまま完了を待ってください。</p><p>iCloud Driveに保存した場合は、アップロードの完了も確認しましょう。<a href="guide.html#backup">作成と保管の手順を見る</a>。</p>'),
        ('復元すると、いまの記録はどうなりますか？', '<p><strong>現在の記録・写真・御城印帳・「行きたい城」は、すべてバックアップの内容に置き換わります。</strong>一部を追加する操作ではありません。いまの記録も残したいときは、先に別の場所へ保存してください。</p><p>復元した後で以前の状態に戻すには、その状態を保存した別のバックアップが必要です。</p>'),
        ('フォルダで保存されました。どう保管すればよいですか？', '<p>写真が多い場合などは、バックアップがいくつかのファイルに分かれます。<strong>フォルダ全体を、中のファイル一式と一緒に保管・移動してください。</strong>一部でも足りないと復元できません。ファイル名や中身は変えずに残してください。</p>'),
        ('iCloud Driveから読み込めません', '<p>通信を確認し、「ファイル」アプリでバックアップのダウンロードが終わっているか確かめてください。分かれているファイルも、すべて必要です。</p><p>保存先によってはアプリから読み込めないことがあります。その場合はフォルダ全体を「このiPhone内」へコピーし、そこから選び直してください。読み取り専用の保存先も、利用できない場合があります。</p>'),
        ('空き容量や写真サイズのエラーが出ました', '<p>端末と保存先の両方に、十分な空きを作ってからやり直してください。画面の必要量は目安です。表示どおりの容量をあらかじめ確保する機能ではありません。</p><p>写真1枚が64MiB（約67MB）を超えると、写真を省かずにバックアップ全体の作成を中止します。元の写真を消さずに保管し、ファイルサイズを確認してください。メモや記録の量にも上限があり、端末や保存先の条件によって作成・復元できない場合があります。困ったときはエラーの文章を添えてお問い合わせください。</p>'),
        ('一つのファイルで共有できないときは？', '<p>「単一ファイルを作成して共有」には1GiB（約1.07GB）の上限があります。大きすぎる場合は、通常の「バックアップを作成」を選んでください。必要に応じて自動でファイルが分かれ、フォルダとして保存されます。分割しても、保存できる総容量を一律に保証するものではありません。</p>'),
        ('途中で中止したフォルダは削除してもよいですか？', '<p>今回作りかけたバックアップだと確認できた場合だけ、「ファイル」で削除してください。完成したバックアップ、元のファイル、その外側のフォルダは消さないでください。</p><p>iCloud Driveからのダウンロードがまだ終わっていないだけの場合もあります。どれか分からないときは、削除せずお問い合わせください。</p>'),
        ('自動で保存されますか？　他の人に中身は見えますか？', '<p>バックアップは、ご自身で操作して保存する機能です。自動バックアップやiCloud同期ではありません。iCloud Driveは保存先の一つとして選べます。</p><p>バックアップは暗号化されていません。入手した人が写真やメモを読める可能性があります。保存先や共有する相手にご注意ください。</p>'),
        ('復元できないバックアップがあります', '<p>アプリを最新版にし、ファイルやフォルダ一式がそろっているか確認してください。壊れたもの、一部が欠けたもの、アプリが対応していないバックアップは復元できません。</p><p>元のファイルを編集して直そうとせず、別の正常なバックアップがあればそちらを使ってください。解決しない場合は、画面に出たエラーを添えてお問い合わせください。</p>'),
        ('以前のバージョンから機種変更できますか？', '<p>このバックアップ機能はv1.3.0以降で使えます。v1.2.0以前の場合は、元のiPhoneのアプリを削除せずに更新し、バックアップを作ってから引き継ぎます。</p><p>記録と写真を確認するまで、元のiPhoneとバックアップを残してください。<a href="guide.html#transfer">機種変更の手順を見る</a>。</p>'),
    ]
    basics = [
        ('写真は何枚まで登録できますか？', '<p>一件の御城印に最大10枚です。お城や案内板の写真も一緒に残せます。写真はiPhoneの写真ライブラリから選びます。アプリから直接撮影する機能はありません。</p>'),
        ('無料でどこまで使えますか？', '<p>御城印と写真の記録、基本の御城印帳、お城の紹介と地図、「行きたい城」、お気に入り、バックアップ・復元は無料です。</p><p>複数の御城印帳を使い分ける機能と、一件の記録をまとめるPDF作成は買い切りのプレミアムで利用できます。月額・年額の支払いはありません。<a href="index.html#premium">無料とプレミアムの違いを見る</a>。</p>'),
        ('「購入を復元」で、記録や写真も戻りますか？', '<p>記録や写真は戻りません。「購入を復元」は、同じApple Accountで以前購入したプレミアムを確認する操作です。設定 →「プレミアム機能」から行えます。</p><p>御城印の記録や写真を戻すには、ご自身で保存したバックアップが必要です。購入状態はバックアップに含まれません。</p>'),
        ('「行きたい城」とお気に入りはどう使い分けますか？', '<p>次に訪れたいお城は「行きたい城」に残せます。御城印を登録したお城は、このリストから外れます。</p><p>お気に入りは、御城印の記録に付ける目印です。特に気に入った記録を見つけやすくできます。</p>'),
        ('写真や記録は、どこに保存されますか？', '<p>普段の記録と写真は、お使いのiPhone内に保存されます。運営者がその内容を自動で集めることはありません。ご自身で保存・共有した場合は、選んだ場所や相手に渡ります。</p><p>地図の表示、購入、アプリの更新確認では通信を使います。現在地を取得する機能はありません。<a href="privacy.html">情報の取り扱いを詳しく見る</a>。</p>'),
    ]
    body = '<nav class="toc" aria-label="質問の目次"><a href="#backup">バックアップ・復元</a><a href="#basics">使い方・購入</a><a href="#contact">お問い合わせ</a></nav>'
    body += '<section id="backup"><h2 id="backup-v13">バックアップ・復元</h2><p>v1.3.0以降で使えます。初めての方は、<a href="guide.html#backup">作成・保管・復元の手順</a>もご覧ください。</p>' + ''.join(faq(q, a) for q, a in backups) + '</section>'
    body += '<section id="basics"><h2>使い方・購入</h2>' + ''.join(faq(q, a) for q, a in basics) + '</section>'
    body += '<section id="contact"><h2>お問い合わせ</h2><p>解決しないときは、こちらへご連絡ください。お使いのiPhone、iOSとアプリのバージョン、困っている操作、表示されたエラーを教えていただけると確認しやすくなります。</p><p class="notice"><a href="mailto:sengoku.souroku.support@gmail.com">sengoku.souroku.support@gmail.com</a></p><p>個人の写真やバックアップそのものを送る必要はありません。</p></section>'
    page('support.html', 'よくある質問・お問い合わせ | 戦国創録 御城印帳', 'バックアップができない、機種変更で引き継ぎたい、購入を確認したい。御城印帳のよくある質問とお問い合わせ先。', document('よくある質問', '使い方で迷ったときや、うまくいかないときに。', body), 'support')


def changelog():
    body = '''<section><p class="eyebrow">v1.3.0</p><h2>大切な記録を、バックアップに。</h2><ul><li>御城印の記録や写真をまとめて保存し、必要なときに復元できるようになりました。</li><li>写真が多い場合も、自動でファイルを分けてフォルダに保存します。</li><li>アプリ内に「ヘルプ・使い方」を追加しました。</li><li>戻るボタンとお気に入りの見た目を分かりやすくしました。</li><li>一覧に戻ったときの位置や絞り込みを保ち、写真のちらつきを抑えました。</li></ul><p>復元すると現在の記録がすべて置き換わります。<a href="guide.html#backup">保存と復元の手順</a>を確認してからお使いください。</p></section>
<section><p class="eyebrow">v1.2.0</p><h2>地図で探す。PDFで残す。</h2><ul><li>日本100名城・続日本100名城の紹介と城マップを追加しました。</li><li>プレミアムで、複数の御城印帳を使い分けられるようになりました。</li><li>一件の記録をPDFにまとめられるようになりました。A4・A5、4つの写真の並べ方や背景を選べます。</li></ul></section>
<section><p class="eyebrow">v1.1 / v1.0</p><h2>御城印を記録して、見返す。</h2><p>御城印の写真、訪問日、メモ、お気に入りを残し、一覧や写真から見返せるアプリとしてスタートしました。使いやすさを少しずつ整えてきました。</p></section>'''
    page('changelog.html', '更新履歴 | 戦国創録 御城印帳', 'バックアップ・復元、城マップ、PDFなど、御城印帳で新しくできるようになったことをご紹介します。', document('これまでの更新', '城巡りの記録を、少しずつ使いやすく。', body))


def privacy():
    body = '''<p class="document-meta">制定日：2026年8月14日<br>最終更新日：2026年12月6日</p>
<section><h2>1. このページについて</h2><p>「戦国創録 御城印帳」（以下「本アプリ」）で扱う情報と、その使い方をご説明します。御城印や旅の記録、写真は、ふだんはお使いのiPhone内に保存されます。</p><p>本アプリは非公式アプリです。公益財団法人日本城郭協会、各城郭、自治体などの公式アプリではありません。日本100名城・続日本100名城の名称や番号は公開情報を参考にしています。内容がこれらの団体によって保証・承認されているものではありません。訪問に必要な最新情報は、各施設の公式案内をご確認ください。</p></section>
<section><h2>2. アプリに登録する情報</h2><p>アカウント登録は不要です。アプリ内に、氏名・メールアドレス・電話番号を運営者へ送るための入力欄はありません。ご自身で次のような情報を登録できます。</p><ul><li>御城印名や城名、都道府県、訪問日、メモ、お気に入り</li><li>御城印帳の名前や、どの帳に記録をまとめるかという情報</li><li>御城印やお城の写真、その種類、写真に添える説明</li><li>「行きたい城」</li><li>登録・変更した日時</li></ul><p>運営者がこれらの記録や写真を自動で集めることはありません。</p></section>
<section><h2>3. 記録の保存とバックアップ</h2><p>記録や写真はiPhone内のアプリ専用の場所に保存されます。運営者のサーバーに自動送信したり、アカウントやiCloudで自動同期したりする機能はありません。アプリを削除した場合のデータの扱いは、iOSや端末の設定にもよります。</p><p>v1.3.0以降では、ご自身の操作で、記録・写真・御城印帳・「行きたい城」をまとめてバックアップできます。保存先はご自身で選びます。iCloud Driveも保存先の一つであり、自動バックアップやiCloud同期ではありません。購入状態はバックアップに含まれません。</p><p>v1.2.0以前には、このアプリ内バックアップ・復元機能はありません。</p></section>
<section><h2>4. 写真を選ぶとき</h2><p>写真を登録するときは、iOSの写真選択画面を使います。ご自身が選んだ写真を記録に保存するために利用し、運営者へ自動送信することはありません。アプリからカメラを起動して直接撮影する機能はありません。</p></section>
<section><h2>5. 地図を表示するとき</h2><p>地図の表示にはAppleの地図サービスを使います。地図を読み込むために、iOSとAppleのサービスの間で通信が発生する場合があります。Appleによる情報の取り扱いは、<a href="https://www.apple.com/legal/privacy/jp/">Appleのプライバシーポリシー</a>をご確認ください。</p><p>城名や紹介文、お城の位置はアプリにあらかじめ収録しています。地図を表示するために、御城印の記録や写真、お気に入り、「行きたい城」を運営者へ送ることはありません。</p></section>
<section><h2>6. 現在地について</h2><p>本アプリは利用者の現在地を取得しません。位置情報の利用許可は求めず、アプリを閉じている間も取得しません。地図には、あらかじめ収録したお城の位置を表示します。</p></section>
<section><h2>7. 通信を使う場面</h2><p>御城印の記録や写真を運営者へ自動送信することはありませんが、次の機能では通信を使います。すべての機能がインターネットなしで使えるわけではありません。</p>
<h3>地図</h3><p>Appleのサービスから地図を読み込むために通信する場合があります。</p>
<h3>プレミアムの購入・購入の復元</h3><p>AppleのApp Storeを使って、価格や購入状態を確認し、購入手続きを行います。プレミアムを利用できるかどうかと、その確認日時をiPhone内に保存します。購入の証明情報や決済情報を運営者のサーバーへ送信・収集することはありません。Appleの取り扱いは、<a href="https://www.apple.com/legal/privacy/jp/">Appleのプライバシーポリシー</a>をご覧ください。</p>
<h3>アプリの更新確認</h3><p>不具合の修正などを届けるため、起動時にExpo社のアプリ更新サービスへ問い合わせます。このとき、次の情報を送ります。</p><ul><li>アプリをインストールするごとに作られる、識別用のランダムな番号。氏名・メールアドレス・Apple Accountの情報や、広告用の端末番号ではありません。</li><li>iOSの種類やアプリの対応バージョン、更新の配信先、現在使っている更新を区別するための情報。</li></ul><p>御城印の記録、写真、メモ、お気に入り、「行きたい城」、御城印帳の内容は送りません。上記の情報は、更新を確認して届けるためにだけ使います。運営者は識別用の番号を個人やアカウントと結び付けず、広告や利用状況の分析、他のアプリやサイトにまたがる行動の追跡には使いません。Expo社の取り扱いは、<a href="https://expo.dev/privacy">Expoのプライバシーポリシー</a>をご確認ください。</p>
<h3>写真・PDFの共有</h3><p>ご自身でiOSの共有画面を操作した場合に、選んだ相手やアプリへ写真・説明文・PDFが渡ります。PDFには、選んだ記録の城名、訪問日、メモ、写真などが含まれる場合があります。PDF用に写真の順番や切り取り、回転を変えても、元の写真や記録は変わりません。共有後の取り扱いは、共有先の方針に従います。</p>
<h3>バックアップの保存・復元</h3><p>v1.3.0以降で保存・共有・復元を選んだときは、iOSのファイル選択画面や共有画面を通して、指定した保存先との間でバックアップを受け渡します。iCloud Driveなどを選ぶと、そのサービスで転送・保存されます。運営者がバックアップの中身を集めることはありません。</p></section>
<section><h2>8. 広告と行動の追跡</h2><p>広告の表示、運営者による利用状況の分析、他社のアプリやサイトにまたがる行動の追跡を行う仕組みは入れていません。行動を追跡するための許可も求めません。更新確認に使う識別用の番号も、これらの目的には使いません。</p></section>
<section><h2>9. 外部サービス</h2><p>地図にはAppleの地図サービス、購入にはApp Store、更新確認にはExpo社のサービスを利用します。それぞれの情報の取り扱いは、各社の規約とプライバシーポリシーに従います。ご自身で選んだ保存先・共有先のサービスについても同様です。</p><p>Googleの地図、外部サービスによる利用状況分析、広告表示、アプリの異常終了を外部へ報告する仕組みは入れていません。</p></section>
<section><h2>10. 情報を第三者に渡すことについて</h2><p>運営者は、登録された記録や写真を販売せず、広告・分析・行動の追跡のために第三者へ提供しません。ご自身で共有やバックアップの保存・復元を行った場合は、選んだ相手や保存先との間で、その情報を受け渡します。</p></section>
<section><h2>11. 記録や写真を削除するとき</h2><p>御城印の記録、写真、「行きたい城」は、それぞれの画面から削除できます。削除したものは、端末内のアプリの保存場所から削除されます。</p><p>アプリを削除すると、通常はアプリ内のデータも端末から削除されます。ただし、iOSや端末の設定によって異なる場合があります。完全に削除したいときは、アプリ内での削除に加えて端末の設定もご確認ください。</p><p>バックアップから復元すると、現在の記録・写真・御城印帳・「行きたい城」がすべて置き換わります。残したい内容は先に別のバックアップへ保存してください。外に保存したバックアップやPDFは、アプリ内での削除やアプリのアンインストールでは消えません。それぞれの保存先で削除してください。</p></section>
<section><h2>12. お子さまの利用について</h2><p>本アプリは、御城印収集や城巡りを楽しむ方に向けたアプリです。アカウント登録や氏名・連絡先の入力は求めていません。お子さまを含む利用者から、個人を特定するための情報を積極的に集めることはありません。</p></section>
<section><h2>13. 大切な情報を守るために</h2><p>記録や写真を守るために、iPhoneの画面ロックなどをお使いください。端末を紛失したときや、他の人と一緒に使うときは、端末側の設定にもご注意ください。</p><p>バックアップは暗号化されていません。ファイルを入手した人が写真やメモを読める可能性があるため、保存先と共有する相手を確認してください。分割されたバックアップは、フォルダ内のファイルをすべてまとめて保管します。<a href="guide.html#backup">保管と復元の注意点を見る</a>。</p></section>
<section><h2>14. お問い合わせ</h2><p>情報の取り扱いについてのご質問は、こちらへご連絡ください。</p><p class="notice"><a href="mailto:sengoku.souroku.support@gmail.com">sengoku.souroku.support@gmail.com</a></p><p><a href="support.html">よくある質問もご覧ください。</a></p></section>
<section><h2>15. このポリシーの見直し</h2><p>アプリの機能や利用するサービス、法律やApp Storeのルールなどが変わった場合に、内容を見直すことがあります。重要な変更がある場合は、このページの最終更新日を変更してお知らせします。</p></section>'''
    page('privacy.html', 'プライバシーポリシー | 戦国創録 御城印帳', '御城印帳に登録する記録や写真、バックアップ、購入、アプリの更新確認で扱う情報についてご説明します。', document('プライバシーポリシー', '記録や写真を、どこに保存し、どんなときに通信するかをご案内します。', body))


if __name__ == '__main__':
    assets(); home(); guide(); support(); changelog(); privacy()
    print('Built post-release v1.3 site locally. Deployment is NOT performed.')
