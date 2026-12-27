# 戦国創録 御城印帳

Public website for App Store support and privacy information.

## 転送専用（2026-12-27から）

このサイトは、公開版アプリ（v1.5.0以前）の「プライバシーポリシー」「サポート」が開く旧URLを保つために残しています。内容の正本は https://gojoin.oritsugu.com/ です。

- 各ページは新公式サイトの同じページへ自動で移動します。`tools/build_redirects.py` で生成し、手で編集しません。
- 旧URLのページを削除しないでください。更新していないアプリから開けなくなります。
- 新公式サイトのページ名や見出しのid（`#contact` など）を変えるときは、ここからの転送も確認してください。
- 以下の説明と画像・スタイルは、転送にする前の記録です。

## ORITSUGU cross-links (2026-12-08)

The five public pages link to https://oritsugu.com/ from both header menus and the footer. The approved artwork is kept unchanged at `assets/brand/oritsugu-horizontal.svg`. The home page and changelog announce the December 8 brand-site launch. Product URLs, app behavior and purchase settings are unchanged. The unverified brand email address is not published.

When editing the shared header or footer, keep `index.html`, `guide.html`, `support.html`, `privacy.html` and `changelog.html` consistent. Preserve the logo's aspect ratio, colors and clear space.

## Files

- `index.html` — product information
- `privacy.html` — Privacy Policy
- `support.html` — support and contact information
- `style.css` — shared styles

The files in this directory are self-contained static assets intended to be copied to the root of a public website repository.
