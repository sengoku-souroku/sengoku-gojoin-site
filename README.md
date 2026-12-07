# 戦国創録 御城印帳

Public website for App Store support and privacy information.

## v1.3公開後の準備ブランチ

`prep/v1.3-site-20261205` は公開前のサイト案です。Pagesの公開元はmainのままです。

**2026-12-07公開済み：** v1.3.0のApp Store配信開始を確認後、公開候補 `5a67fa4` の17ファイルをmain `8308257` へ反映しました（SHA-256 17/17一致、公開URLの実描画635/635 PASS、実機Safari／VoiceOverはUNVERIFIED）。→ [公開記録](docs/v1.3-site/RELEASE_CANDIDATE.md)
一般公開HOLDを解除せず、準備ブランチをそのまま公開しないでください。

- [原稿・参照資料・検証結果](docs/v1.3-site/PREPARATION.md)
- [一般利用者向け文章の見直し・変更前後](docs/v1.3-site/COPY_REVIEW.md)
- [共通UI・ナビゲーション監査と比較画像](docs/v1.3-site/UI_AUDIT.md)
- [情報設計の整理・高さ比較・最新プレビュー](docs/v1.3-site/INFORMATION_DESIGN.md)
- [スマートフォン幅の修正・実測検証](docs/v1.3-site/LAYOUT_FIX.md)
- [公開切替・ロールバック手順](docs/v1.3-site/PUBLISH_RUNBOOK.md)
- ローカルプレビュー：<http://127.0.0.1:4174/>（`python scripts/serve-preview.py --port 4174`）

## Files

- `index.html` — product information
- `privacy.html` — Privacy Policy
- `support.html` — support and contact information
- `style.css` — shared styles

The files in this directory are self-contained static assets intended to be copied to the root of a public website repository.
