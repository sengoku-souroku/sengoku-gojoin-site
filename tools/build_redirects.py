"""旧公開URLを維持し、新公式サイトの固定対応先へ転送する。公開操作はしない。"""
from pathlib import Path
import html, json

ROOT=Path(__file__).resolve().parents[1]
ORIGIN='https://gojoin.oritsugu.com/'
PAGES={'index.html':('','御城印帳 公式サイト'),'privacy.html':('privacy.html','プライバシーポリシー'),
       'support.html':('support.html','よくある質問・お問い合わせ'),'guide.html':('guide.html','使い方'),
       'changelog.html':('changelog.html','更新履歴'),'features/index.html':('features/','全機能一覧'),
       'roadmap/index.html':('roadmap/','開発ロードマップ')}
for file,(route,title) in PAGES.items():
    target=ORIGIN+route;link=html.escape(target,quote=True);label=html.escape(title)
    # noscript内だけにmeta refreshを置き、JSによるクエリ・フラグメント保持と競合させない。
    script='const destination = new URL('+json.dumps(target)+'); destination.search = location.search; destination.hash = location.hash; location.replace(destination.href);'
    text=f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{label}へ移動します | 御城印帳</title><link rel="canonical" href="{link}">
<script>{script}</script><noscript><meta http-equiv="refresh" content="0;url={link}"></noscript>
</head><body><main><h1>公式サイトのページへ移動します</h1>
<p>御城印帳の公式サイトはこちらです。自動で移動しない場合は、次のリンクを開いてください。</p>
<p><a href="{link}">{label}を開く</a></p><p>お使いのアプリを更新せずにご覧いただけます。</p>
</main></body></html>
'''
    path=ROOT/file;path.parent.mkdir(parents=True,exist_ok=True);path.write_text(text,encoding='utf-8',newline='\n')
print(f'Generated {len(PAGES)} fixed-destination redirect pages')
