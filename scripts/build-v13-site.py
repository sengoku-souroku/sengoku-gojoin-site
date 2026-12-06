"""Build the static, post-release v1.3 site. Does not deploy or call ASC.

Requires Pillow only for local image optimization. Archived source images stay intact.
HTML copy is maintained here; style.css is maintained directly.
"""
from pathlib import Path
from html import escape
from PIL import Image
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
        ('map', ROOT/'assets/screens/map.jpg'),
    ]
    for name, source in inputs:
        with Image.open(source) as original:
            im = original.convert('RGB')
            crop = None
            if name == 'map':
                # Screen pixels from the existing map poster, excluding its copy/artwork.
                crop = [148, 510, 493, 1233]
                im = im.crop(crop)
            for width in (360, 720):
                scaled = im.resize((width, round(im.height*width/im.width)), Image.Resampling.LANCZOS)
                target = SITE/f'{name}-{width}.webp'
                scaled.save(target, 'WEBP', quality=88, method=6)
                row = record(source, target, scaled.size)
                if crop: row['crop'] = crop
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
    return f'''<a class="skip-link" href="#main">本文へ移動</a>
<aside class="preview-notice" data-preview-notice hidden>ローカル確認用：v1.3.0一般公開後のサイト案です。現在の公開版はv1.2.0、v1.3.0の一般公開はHOLDです。</aside>
<header class="site-header"><div class="shell header-inner">
<a class="brand-link" href="index.html" aria-label="戦国創録 御城印帳 ホーム"><span class="brand-mark">戦国創録</span><span class="brand-name">御城印帳</span></a>
<nav class="header-nav" aria-label="メインナビゲーション"><a href="index.html#features">機能</a><a href="index.html#screens">アプリ画面</a><a href="index.html#roadmap">今後の構想</a><a href="guide.html"{current('guide')}>使い方</a><a href="support.html"{current('support')}>サポート</a></nav>
</div></header>'''


def footer():
    return f'''<footer class="site-footer"><div class="shell footer-inner"><div><p class="footer-brand">戦国創録 御城印帳</p><p>御城印と、城巡りの思い出を一冊に。</p></div>
<nav class="footer-nav" aria-label="フッターナビゲーション"><a href="index.html">ホーム</a><a href="guide.html">使い方</a><a href="support.html">サポート</a><a href="changelog.html">更新履歴</a><a href="privacy.html">プライバシー</a><a href="{STORE}" target="_blank" rel="noopener noreferrer">App Store</a></nav>
<p class="disclaimer">本アプリは非公式アプリです。公益財団法人日本城郭協会、各城郭・自治体等の公式アプリではありません。日本100名城・続日本100名城の名称・番号は公開情報を参照しています。訪問時の最新情報は施設の公式案内をご確認ください。</p>
<p class="trademark">Apple and the Apple logo are trademarks of Apple Inc. App Store is a service mark of Apple Inc.</p></div></footer>'''


def page(name, title, description, body, active=''):
    url = BASE + ('' if name == 'index.html' else name)
    html = f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description)}"><link rel="canonical" href="{url}">
<meta name="apple-itunes-app" content="app-id=6801572125"><meta property="og:type" content="website"><meta property="og:locale" content="ja_JP">
<meta property="og:site_name" content="戦国創録 御城印帳"><meta property="og:title" content="{escape(title)}"><meta property="og:description" content="{escape(description)}"><meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/screens/home.jpg"><meta name="twitter:card" content="summary"><link rel="stylesheet" href="style.css"><script src="preview.js" defer></script></head>
<body>{header(active)}{body}{footer()}</body></html>\n'''
    (ROOT/name).write_text(html, encoding='utf-8')


def shot(name, title, text, alt):
    return f'''<figure class="screen-card"><a class="screen-image" href="assets/site-v13/{name}-720.webp" target="_blank" rel="noopener noreferrer" aria-label="{title}の画面を大きく見る（新しいタブ）"><img src="assets/site-v13/{name}-360.webp" srcset="assets/site-v13/{name}-360.webp 360w, assets/site-v13/{name}-720.webp 720w" sizes="(max-width: 599px) 44vw, (max-width: 999px) 32vw, 240px" width="360" height="783" loading="lazy" decoding="async" alt="{alt}"></a><figcaption><h3>{title}</h3><p>{text}</p><a class="text-link" href="assets/site-v13/{name}-720.webp" target="_blank" rel="noopener noreferrer">画面を大きく見る<span class="sr-only">：{title}（新しいタブ）</span></a></figcaption></figure>'''


def home():
    features = [
      ('御城印を登録・整理','御城印名、訪問日、メモを記録。検索や都道府県の絞り込みで見返せます。','無料'),
      ('写真も、旅の記録に','御城印や天守、案内板の写真を1件に最大10枚。種類・キャプションも整理できます。','無料'),
      ('200城を地図で探す','日本100名城・続日本100名城の城情報と地図。登録済み・未登録などで絞り込めます。','無料'),
      ('次に行きたい城を残す','行きたい城とお気に入りを登録して、次の城巡りの参考に。現在地は取得しません。','無料'),
      ('記録の広がりを振り返る','ホームで記録・写真の数や訪問状況を確認。都道府県ごとの進捗も見られます。','無料'),
      ('大切な記録をバックアップ','自分で保存先を選ぶ手動バックアップ。大きい場合は自動分割します。','無料'),
      ('御城印帳を使い分ける','地域ごと、旅ごと、テーマごとに複数の帳を作成・切り替え・名前変更。','プレミアム'),
      ('一件の記録をPDFに','写真最大10枚、A4/A5、4つのレイアウトと背景から選び、保存・印刷・共有。','プレミアム'),
    ]
    cards=''.join(f'<article class="feature-card"><div class="card-top"><span class="card-number">{i:02}</span><span class="tag {"premium" if label=="プレミアム" else ""}">{label}</span></div><h3>{title}</h3><p>{text}</p></article>' for i,(title,text,label) in enumerate(features,1))
    plans=[
      ('城巡りカレンダー','登城予定や訪問履歴をカレンダーで確認し、次の計画や過去の記録を振り返る機能を検討しています。'),
      ('登城タイムライン','訪れたお城や御城印の記録を、時系列・年別で振り返りやすくする構想です。'),
      ('地図機能の強化','現在の城マップを基に、訪問済み・行きたい城や地域別の進捗を、もっと把握しやすくすることを検討しています。'),
      ('城巡り旅ノート','一度の旅行で訪れた複数のお城、写真、メモを、一つの旅としてまとめる機能の構想です。'),
      ('写真タイムライン','御城印や城郭の写真を時系列で振り返り、旅の思い出を楽しめる見せ方を検討しています。'),
      ('城巡りの達成記録','訪問数や地域別進捗をより豊かに振り返る、達成の記録・記念PDF・まとめ地図などを検討しています。'),
    ]
    roadmap=''.join(f'<article class="roadmap-card"><span class="plan-label">検討中</span><h3>{title}</h3><p>{text}</p></article>' for title,text in plans)
    gallery=shot('entry','旅の記憶を登録','写真・訪問日・メモを一つの記録に。','御城印の登録画面。写真追加、御城印名、メモ、お気に入りの入力欄。')+shot('detail','写真と記録を見返す','御城印と城の写真をまとめて表示。','御城印詳細。代表写真と複数の写真、城名、PDF作成ボタン。')+shot('map','次の城を探す','日本100名城・続日本100名城を地図で。','城マップ。名城区分と都道府県で絞り込んだ城のピン。')+shot('pdf','自分だけのPDFへ','用紙・レイアウト・背景を選択。','PDF作成画面。A4とA5、4つのレイアウト、背景の選択。')
    body=f'''<main id="main">
<section class="hero"><div class="shell hero-layout"><div class="hero-copy"><p class="eyebrow">SENGOKU SOUROKU — GOJOIN BOOK</p><p class="hero-brand">戦国創録 御城印帳</p><h1>御城印と、<br>城巡りの思い出を<br><span>一冊に。</span></h1><p class="hero-lead">あの日の御城印も、天守からの眺めも。<br>集める楽しさと、旅を振り返る楽しさを、<br class="desktop-break">あなたのiPhoneに。</p><div class="actions">{badge()}<a class="button secondary" href="#new">v1.3の新機能を見る <span aria-hidden="true">↓</span></a></div><p class="hero-meta">iPhone専用・iOS 15.1以降<br>アプリ本体は無料。一部機能は買い切りのプレミアム。</p></div>
<figure class="hero-art"><img src="assets/site-v13/hero-480.webp" srcset="assets/site-v13/hero-480.webp 480w, assets/site-v13/hero-800.webp 800w" sizes="(max-width: 759px) 80vw, 440px" width="800" height="1373" alt="御城印帳の実際のホーム画面。記録や写真の数を確認できる画面を、城と水墨画の風景に重ねた画像。" fetchpriority="high"><figcaption>御城印を集める。その先の思い出も残す。</figcaption></figure></div></section>
<section id="new" class="new-section"><div class="shell"><div class="new-layout"><div><p class="eyebrow">WHAT'S NEW — v1.3.0 <span class="tag light-tag">無料</span></p><h2>大切な一冊を、<br>自分の手で守る。</h2><p>記録・写真・御城印帳・行きたい城を、まとめてバックアップ。<br>保存したファイルから、必要なときに復元できます。</p><a class="button light" href="guide.html#backup">バックアップの使い方を見る <span aria-hidden="true">→</span></a></div>
<div class="format-panel"><p class="format-caption">保存形式のイメージ（アプリ画面ではありません）</p><div class="file-row"><span class="file-mark" aria-hidden="true">01</span><div><strong>単一ファイル</strong><code>backup.sgbk</code></div></div><div class="file-row"><span class="file-mark" aria-hidden="true">02</span><div><strong>大きい場合は自動分割</strong><span>フォルダの中のファイル一式</span></div></div><p>形式を事前に選ぶ必要はありません。</p></div></div>
<ol class="backup-steps"><li><span>1</span><div><h3>保存先を選ぶ</h3><p>設定の「バックアップ / 復元」から手動で作成。</p></div></li><li><span>2</span><div><h3>一式を保管する</h3><p>iCloud Driveや「このiPhone内」など、ご自身の保存先へ。</p></div></li><li><span>3</span><div><h3>必要なときに復元</h3><p>機種変更時も、対応する版でファイル・フォルダを選択。</p></div></li></ol>
<p class="backup-warning"><strong>復元は全置換です。</strong> 現在のデータをバックアップ内容で置き換えます。残したいデータは先に別の場所へ保存してください。自動同期・自動バックアップではなく、バックアップは暗号化されません。<a href="support.html#backup">容量や保存先の注意事項</a></p></div></section>
<section id="features" class="section shell"><header class="section-heading"><p class="eyebrow">COLLECT · RECORD · REMEMBER</p><h2>集める。巡る。<br class="mobile-break">思い出す。</h2><p>御城印と写真を整理しながら、あなたらしい城巡りの記録を。</p></header><div class="feature-grid">{cards}</div></section>
<section id="screens" class="section tinted"><div class="shell"><header class="section-heading"><p class="eyebrow">APP SCREENS</p><h2>旅の記録に、<br class="mobile-break">すぐ手が届く。</h2><p>実際のアプリ画面で、できることをご紹介します。</p></header><div class="screen-grid">{gallery}</div><p class="small-note">掲載画面はv1.3の画面素材と継続機能の実画面です。表示は端末・OS・適用済みのアプリ更新により異なる場合があります。</p></div></section>
<section class="section shell"><div class="usage-layout"><header class="section-heading"><p class="eyebrow">YOUR CASTLE JOURNEY</p><h2>一枚から始まる、<br>あなたの城巡り。</h2><p>記録の使い方は、旅の数だけ。</p></header><ol class="usage-list"><li><span>01</span><div><h3>集めた御城印を、見つけやすく。</h3><p>写真と名前を残して、検索やお気に入りで整理。</p></div></li><li><span>02</span><div><h3>訪れた城の景色を、もう一度。</h3><p>訪問日・メモ・写真から、旅のひとときを振り返る。</p></div></li><li><span>03</span><div><h3>次の「行きたい」を見つける。</h3><p>城情報と地図を見ながら、気になる城を登録。</p></div></li><li><span>04</span><div><h3>一件の記録を、紙の思い出にも。</h3><p>プレミアムのPDF出力で保存・印刷・共有。</p></div></li><li><span>05</span><div><h3>大切な一冊を、手元に保管。</h3><p>手動バックアップを残して、端末の故障や機種変更に備える。</p></div></li></ol></div></section>
<section id="premium" class="section tinted"><div class="shell"><header class="section-heading"><p class="eyebrow">FREE &amp; PREMIUM</p><h2>まずは無料で。<br>もっと楽しむなら、買い切りで。</h2></header><div class="pricing-grid"><article class="price-card"><p class="eyebrow">FREE</p><h3>いつもの城巡りに</h3><p class="price">無料</p><ul><li>御城印・写真の記録と整理</li><li>基本の御城印帳、城情報・地図</li><li>行きたい城・お気に入り・進捗</li><li>バックアップ・復元、ヘルプ</li></ul></article><article class="price-card premium-card"><p class="eyebrow">PREMIUM LIFETIME</p><h3>旅の残し方を、もっと自由に</h3><p class="price">¥800 <span>買い切り</span></p><ul><li>複数の御城印帳の作成・切り替え</li><li>写真最大10枚を使う複数ページPDF</li><li>A4/A5・4つのレイアウト・5つの背景</li><li>PDFだけの写真選択・並び替え・トリミング・回転</li></ul><p class="small-note">日本のApp Storeでの価格。購入時のストア表示をご確認ください。月額・年額課金ではありません。購入状態は同じApple Accountで復元します。</p></article></div></div></section>
<section id="roadmap" class="section shell"><header class="section-heading"><p class="eyebrow">ROADMAP — これからの構想</p><h2>城巡りを、もっと楽しく。</h2><p>御城印を集める楽しさから、訪れたお城の思い出を振り返る楽しさへ。<br>御城印帳は、これからも機能の充実を予定しています。</p></header><p class="roadmap-intro">以下は<strong>現在のアプリには搭載されていない、検討中の機能</strong>です。提供時期・バージョン・提供形態や価格は未定です。</p><div class="roadmap-grid">{roadmap}</div><p class="roadmap-note">掲載内容は今後の開発構想です。提供時期・機能・仕様は変更になる場合があります。</p></section>
<section class="section tinted"><div class="shell information-grid"><article><p class="eyebrow">HELP &amp; GUIDE</p><h2>はじめてでも、<br>迷わず使えるように。</h2><p>登録からバックアップまで、操作と注意点をご案内します。</p><div class="actions"><a class="button secondary" href="guide.html">使い方を見る</a><a class="text-link" href="support.html">よくある質問・お問い合わせ →</a></div></article><article class="update-card"><p class="eyebrow">VERSION 1.3.0</p><h3>今回のアップデート</h3><ul><li>手動バックアップ・復元と自動分割に対応</li><li>ヘルプ・使い方を追加</li><li>戻る・お気に入りの表示を改善</li><li>一覧復帰時の表示と写真のちらつきを改善</li></ul><a class="text-link" href="changelog.html">過去の更新履歴も見る →</a></article></div></section>
<section class="final-cta shell"><p class="eyebrow">YOUR OWN GOJOIN BOOK</p><h2>次の城巡りから、<br>思い出を一冊に。</h2>{badge()}<p>アカウント登録不要。記録はあなたのiPhoneに。</p></section>
</main>'''
    page('index.html','戦国創録 御城印帳 | 御城印と、城巡りの思い出を一冊に。','御城印・写真・訪問記録をiPhoneに。日本100名城・続日本100名城の地図、買い切りのPDF・複数帳、v1.3の手動バックアップ・自動分割に対応。',body)


def document(title, subtitle, body):
    return f'<main id="main" class="shell page-main"><article class="document"><header class="document-header"><p class="eyebrow">GOJOIN BOOK / GUIDE &amp; SUPPORT</p><h1>{title}</h1><p class="lead">{subtitle}</p></header>{body}</article></main>'


def guide():
    body='''<nav class="toc" aria-label="使い方の目次"><strong>目次</strong><a href="#record">登録と写真</a><a href="#browse">記録・城マップ</a><a href="#premium">御城印帳とPDF</a><a href="#backup">バックアップ・復元</a><a href="#transfer">機種変更</a></nav>
<section id="record"><h2>01　御城印と写真を記録する</h2><ol><li>「御城印」タブの「御城印を登録」を開きます。</li><li>御城印名と写真を入力します。写真未選択では登録できません。</li><li>城・都道府県・訪問日・メモ・お気に入りを設定して登録します。</li></ol><p>写真は1件最大10枚。種類・キャプション・代表写真を整理できます。詳細の「編集」で変更し、「更新」で保存、「キャンセル」で編集をやめます。</p></section>
<section id="browse"><h2>02　記録を探す・城マップを見る</h2><p>「御城印」タブで御城印名やメモを検索し、都道府県・お気に入りなどで絞り込めます。「画像」タブでは写真から探せます。</p><p>ホームではコレクションの件数、日本100名城・続日本100名城や都道府県の進捗を確認できます。地図は収録した200城の位置を表示し、登録済み・未登録などで絞り込めます。ユーザーの現在地は取得しません。「行きたい城」を登録して次の訪問の参考にできます。</p></section>
<section id="premium"><h2>03　御城印帳を使い分ける・PDFを作る</h2><p>無料では基本の御城印帳を利用できます。買い切りのプレミアムでは複数の帳の作成・切替・名称変更とPDF出力を利用できます。</p><p>記録の詳細で「PDFを作成」を開き、写真最大10枚、用紙A4/A5、作品・写真・アルバム・一覧のレイアウト、白・生成り・薄墨・淡い朱・和紙の背景を選びます。写真の選択・順番・トリミング・回転はPDFだけに反映し、元の写真は変わりません。ページの見本で確認後、印刷や共有画面から保存できます。</p><p>購入状態はバックアップに含まれません。以前の購入は同じApple Accountで、設定 →「プレミアム機能」→「購入を復元」から確認します。</p></section>
<section id="backup"><h2 id="backup-v13">04　バックアップ・復元（v1.3.0以降）</h2><p>無料の手動保存機能です。対象は記録・写真・御城印帳・行きたい城。購入状態やSQLiteの生ファイルは含まれません。自動バックアップ・iCloud同期ではありません。</p>
<h3>バックアップを作成する</h3><ol><li>設定 →「バックアップ / 復元」→「バックアップを作成」を押します。</li><li>「ファイル」で保存先を選びます。小さい場合は.sgbk、大きい場合は自動分割フォルダになります。</li><li>作成中はアプリを開いたままにし、完了後に「ファイル」で保存を確認します。iCloud Driveではアップロード完了も確認してください。</li></ol><p>分割フォルダのindex.json・data.json・すべてのpartファイル一式が必要です。フォルダ全体で保管・移動し、中身を編集・削除しないでください。単一ファイルを共有したい場合は「共有・AirDropを使う」→「単一ファイルを作成して共有」を使えます。上限を超えるときは通常の作成操作を使ってください。</p>
<h3>バックアップから復元する</h3><ol><li>残したい現在のデータは、先に別の保存先へバックアップします。</li><li>.sgbkは「バックアップファイルを選ぶ」、分割は「バックアップフォルダを選ぶ」でフォルダ全体を選択します。</li><li>事前検証後の件数・作成日時・必要な空き容量・現在の城情報にない行きたい城の除外件数を確認します。</li><li>「すべて置き換えて復元」で明示確認し、処理完了を待ちます。</li></ol><p class="notice"><strong>復元は全置換です。</strong> 現在の記録・写真・御城印帳・行きたい城を置き換え、追加・結合はしません。確定後に元へ戻すには、別に保存したバックアップが必要です。</p>
<h3>安全に保管するために</h3><ul><li>バックアップは暗号化されません。保存先と共有相手に注意してください。</li><li>写真1枚64MiBを超える場合は、写真を黙って除外せず全件バックアップを拒否します。JSONにも8MiB・250,000ノードの制限があります。</li><li>必要容量は見積りで、領域を予約しません。端末と保存先の両方に十分な余裕を確保してください。特定の総容量や全端末での成功は保証しません。</li><li>読めないproviderはフォルダ全体を「このiPhone内」へコピーして選び直します。iCloud未取得時はダウンロードと通信を確認してください。</li><li>中断した未完成のフォルダは、今回の未完成物と確認できた場合だけ「ファイル」で手動削除します。原本・完成したバックアップ・親フォルダは消さないでください。</li></ul><p><a href="support.html#backup">復元できない・空き容量が足りないときのFAQ</a></p></section>
<section id="transfer"><h2>05　機種変更で引き継ぐ</h2><ol><li>元の端末のアプリを削除せず、v1.3.0以降へ更新します。v1.2.0以前にはこのバックアップ機能がありません。</li><li>元の端末で手動バックアップを作成し、移行先でアクセスできる場所にファイル・フォルダ一式を保管します。</li><li>移行先の対応する版で、上記の復元操作と全置換確認を行います。移行先のデータを残したい場合は先に別途保存します。</li><li>記録・写真を確認するまで、元の端末のアプリとバックアップ原本を消さないでください。購入の復元は別操作です。</li></ol><p>アプリ削除や故障の後に、まだ作成していなかったバックアップを作ることはできません。不明な点は<a href="support.html">サポート</a>をご確認ください。</p></section>'''
    page('guide.html','使い方 | 戦国創録 御城印帳','御城印の登録、写真整理、PDF、手動バックアップ・全置換の復元、機種変更の手順と注意事項。',document('御城印帳の使い方','はじめの一枚から、大切な記録の保管まで。',body),'guide')


def faq(q, a):
    return f'<details class="faq-item"><summary>{q}</summary><div class="faq-answer">{a}</div></details>'


def support():
    basics=[
     ('どこにデータが保存されますか？','<p>記録・写真は端末内です。開発者運営サーバーへ自動送信しません。ユーザーが保存・共有を選んだ場合は、選んだ保存先へ対象データが渡ります。地図・購入・アプリ更新はAppleやExpoの通信を利用します。<a href="privacy.html">詳しくはプライバシーポリシーへ。</a></p>'),
     ('写真は何枚まで登録できますか？','<p>1件最大10枚です。御城印・城郭写真・案内板・パンフレット・その他の種類とキャプションを整理できます。写真ライブラリから選択し、アプリから直接撮影する機能はありません。</p>'),
     ('城マップ・行きたい城では何ができますか？','<p>日本100名城・続日本100名城200城を地図で表示し、登録済み・未登録などで絞り込めます。現在地は取得しません。「行きたい城」を登録でき、訪れて御城印を登録した城はリストから外れます。</p>'),
     ('無料とプレミアムの違いは？','<p>記録・写真、基本の帳・城情報・地図、バックアップ・復元は無料。複数の御城印帳の作成・切替と、御城印1件の写真をまとめるPDF出力が買い切りPremium Lifetimeの対象です。月額・年額課金ではありません。価格は購入画面のストア表示で確認してください。</p>'),
     ('購入を復元すると記録も戻りますか？','<p>戻りません。設定 →「プレミアム機能」→「購入を復元」は、同じApple Accountで購入状態を確認する操作です。記録・写真の復元にはデータバックアップが必要です。PDFの写真調整は元写真を変更しません。</p>'),
    ]
    backups=[
     ('バックアップはどう作りますか？','<p>v1.3.0以降で、設定 →「バックアップ / 復元」→「バックアップを作成」から保存先を選びます。通常は形式を選ばず、量に応じて.sgbkまたは分割フォルダを自動選択します。iCloud Driveでは「ファイル」でアップロード完了も確認してください。<a href="guide.html#backup">詳しい手順</a>。</p>'),
     ('復元で、今のデータはどうなりますか？','<p><strong>記録・写真・御城印帳・行きたい城を全置換します。</strong>追加・結合ではありません。現在のデータは先に別の場所へバックアップし、件数や内容を確認後「すべて置き換えて復元」を選びます。写真などの検証後にデータベースを確定しますが、確定後に戻すには別のバックアップが必要です。</p>'),
     ('分割フォルダはどのファイルが必要ですか？','<p>index.json・data.json・すべてのpartファイルが必要です。フォルダ全体で保存・移動してください。一部欠損や破損の場合は復元を拒否します。原本を編集せず、別の正常なバックアップを使ってください。</p>'),
     ('iCloudから読めない・復元できないときは？','<p>通信とダウンロード完了を確認します。読み取り専用などのproviderが使えない場合は、フォルダ全体を「このiPhone内」へコピーして選び直してください。アプリが対応していない版や破損ファイルを編集して復元しようとせず、エラー文を添えてお問い合わせください。</p>'),
     ('空き容量・写真サイズのエラーが出たら？','<p>端末と保存先の両方の空きを増やします。必要容量は見積りで、領域予約ではありません。写真1枚64MiB超は写真を除外せず全体の作成を拒否します。元写真を安全に保管したうえでサイズを確認してください。JSONは8MiB・250,000ノードが上限です。自動分割でも特定の総容量や全端末の成功は保証しません。</p>'),
     ('中止した後のフォルダは消してよいですか？','<p>今回作った未完成物と確認できた場合だけ「ファイル」で手動削除してください。完成バックアップ、親フォルダ、原本は消さないでください。iCloud未取得と未完成は別です。不明なら削除せずお問い合わせください。</p>'),
     ('自動同期・暗号化はありますか？','<p>ありません。iCloud Driveはユーザーが選ぶ保存先で、自動バックアップやiCloud同期ではありません。バックアップは暗号化されず、メモ・写真を含みます。保存先と共有相手に注意してください。</p>'),
     ('旧バージョン・機種変更ではどうすればよいですか？','<p>v1.2.0以前にはアプリ内バックアップ・復元がありません。元の端末を削除せずv1.3.0以降へ更新し、手動で保存してから移行先で復元します。移行完了まで元データ・原本を保持してください。<a href="guide.html#transfer">機種変更の手順</a>。作成前に失われたデータを取り戻す機能ではありません。</p>'),
    ]
    body='<nav class="toc" aria-label="サポート目次"><a href="#backup">バックアップ・復元</a><a href="#basics">基本操作・購入</a><a href="#contact">お問い合わせ</a></nav>'
    body+='<section id="backup"><h2 id="backup-v13">バックアップ・復元のFAQ</h2><p>v1.3.0以降の案内です。まずは<a href="guide.html#backup">作成・保管・復元の手順</a>をご確認ください。</p>'+''.join(faq(q,a) for q,a in backups)+'</section>'
    body+='<section id="basics"><h2>基本操作・購入のFAQ</h2>'+''.join(faq(q,a) for q,a in basics)+'</section>'
    body+='<section id="contact"><h2>お問い合わせ</h2><p>アプリとiOSのバージョン、端末機種、操作手順、エラーメッセージを添えてご連絡ください。バックアップや個人の写真を送る必要はありません。</p><p class="notice"><a href="mailto:sengoku.souroku.support@gmail.com">sengoku.souroku.support@gmail.com</a></p><p>アカウント登録・サインインは不要です。本アプリについてのご質問は運営者へお寄せください。</p></section>'
    page('support.html','サポート・FAQ | 戦国創録 御城印帳','バックアップ・全置換の復元、機種変更、写真管理、プレミアム購入についてのFAQとお問い合わせ。',document('サポート・FAQ','困ったときの確認方法と、お問い合わせ先。',body),'support')


def changelog():
    body='''<section><p class="eyebrow">VERSION 1.3.0</p><h2>大切な記録を、自分で守る。</h2><ul><li>手動バックアップ・復元に対応。大容量時は自動分割。</li><li>「ヘルプ・使い方」を追加。</li><li>戻るボタン・お気に入りスイッチの視認性を改善。</li><li>画面復帰時の表示更新・スクロール保持・写真のちらつきを改善。</li></ul><p>復元は全置換です。<a href="guide.html#backup">操作と注意事項</a>をご確認ください。</p></section>
<section><p class="eyebrow">VERSION 1.2.0</p><h2>地図と、一冊の作品づくり。</h2><ul><li>日本100名城・続日本100名城の城情報と城マップを追加。</li><li>買い切りプレミアムの複数御城印帳・PDF作成を追加。</li><li>A4/A5・4つのレイアウト・背景・PDFだけの写真調整に対応。</li></ul></section>
<section><p class="eyebrow">VERSION 1.1 / 1.0</p><h2>御城印を記録し、見返す。</h2><p>御城印・写真の登録、訪問日・メモ・お気に入り、一覧検索と写真管理を基盤に、表示・操作の安定性を改善してきました。</p></section>'''
    page('changelog.html','更新履歴 | 戦国創録 御城印帳','御城印帳v1.3のバックアップ・復元、v1.2の城マップ・PDFと、これまでの更新内容。',document('更新履歴','少しずつ、城巡りの記録を使いやすく。',body))


if __name__ == '__main__':
    assets(); home(); guide(); support(); changelog()
    print('Built post-release v1.3 site locally. Deployment is NOT performed.')
