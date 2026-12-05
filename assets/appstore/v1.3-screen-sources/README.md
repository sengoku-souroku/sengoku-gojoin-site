# v1.3 画面差し替え素材（販促画像の完成品ではありません）

ユーザー提供の `gojoin_v13_screens_and_site_assets_updated.zip` を、バイト列を変更せず保管しています。`extracted/` は同ZIPの展開物です。既存の販促画像は `../v1.2-original/` に保持します。

- ZIP容量：8,410,420 bytes
- ZIP SHA-256：`34d9a9070d74c1f7732fe452c12b332a80908f5edff5476c60f4cad9af0dfe3a`
- 展開物：19ファイル
- 各ファイルの容量・SHA-256・画像寸法：`source-integrity.json`
- 展開時の画像加工：なし

## 差し替え対象

| 販促画像の順番 | 新しい画面素材（`extracted/app_store_6_3_1206x2622/`） | 既存販促画像 |
|---|---|---|
| 2 | `02_entry.png` | `02_register.png` |
| 4 | `04_detail.png` | `04_detail.png` |
| 7 | `07_books.png` | `07_premium_books.png` |
| 8 | `08_pdf_settings.png` | `08_premium_pdf_layout.png` |
| 10 | `10_pdf_preview.png` | `10_premium_pdf_preview.png` |

完成画像は1206×2622pxとし、別フォルダへ出力します。1・3・5・6・9枚目は変更しません。対象5枚も、金色の雲・水墨画・キャッチコピー・iPhone本体を保持し、表示画面部分のみを差し替える対象です。

## 素材の画質について

ZIP内のREADMEおよびmanifestによると、4枚目と10枚目は706×1536pxの縮小画像を元に拡大した素材です。1206×2622pxのPNGであることは、元情報の解像度を保証しません。原本に存在しない文字や細部を描き足して補うことはしません。

`website_assets/` と `site_image_preview.html` は提供素材の一部として保管しています。Webサイトへの反映や公開を意味しません。App Store Connectへの登録も未実施です。
