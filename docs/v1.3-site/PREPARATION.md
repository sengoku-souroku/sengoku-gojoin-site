# v1.3.0一般公開後の公式サイト案

作業日：2026-12-06。対象：`prep/v1.3-site-20261205`。

文章の最新版は [COPY_REVIEW.md](COPY_REVIEW.md)。以下は初回準備 `d4a9491` 時点の設計・85件検証の記録であり、最新版では全5ページの文章を一般利用者向けに改め、91件の検証と更新プレビューを用意している。

最新のUI・ナビゲーション点検は [UI_AUDIT.md](UI_AUDIT.md) を参照（105件＋ナビゲーション24件、4画面幅×5ページ、更新プレビュー）。以下の初回準備記録を補足する。

その後の情報順・4カテゴリー・画像2列表示・ページ高さの記録は [INFORMATION_DESIGN.md](INFORMATION_DESIGN.md) を参照（111件＋24件）。

スマートフォン幅で本文・背景が56px狭くなっていた不具合の修正と、6画面幅の実描画検証は [LAYOUT_FIX.md](LAYOUT_FIX.md) を参照（サイト115件＋ナビゲーション24件＋実測635件）。

**公開候補は `5a67fa4` に確定（[RELEASE_CANDIDATE.md](RELEASE_CANDIDATE.md)）。以下は経緯の記録。**

**準備・レビュー用。GitHub Pagesへの公開は未実施。一般公開HOLDを維持する。**
公開中のmainは `a88f7874e6b0dffe51d3bef714f221f8e511e6d8`。
Pagesの読み取り確認結果は `legacy / main / / / built`。準備ブランチへのpushはPagesの公開元を変更しない。

## 構成と意図

| ページ | 内容 |
| --- | --- |
| index.html | ヒーロー、v1.3新機能、8つの機能、実画面4点、活用事例、無料／プレミアム、今後の構想6点、使い方・更新履歴、App Store導線 |
| guide.html | 登録・写真、検索・城マップ、複数帳・PDF、バックアップ／全置換、機種変更 |
| support.html | バックアップ8問＋基本操作／購入5問、お問い合わせ |
| changelog.html | v1.3、従来v1.2の更新内容、v1.1／v1.0の概要。未確認の公開日は記載しない |
| privacy.html | 現行mainのポリシーを維持。公開準備中の一時案内だけを公開後向けに除き、canonicalとローカル注意表示を追加 |

生成り・深緑・控えめな金と朱、明朝見出しを継承。スマートフォンでは縦の読書順、PCでは余白のある段組みを使う。余分なカルーセル、アニメーション、追跡・外部フォントを追加していない。
主CTAはApp Store。バックアップは保存／保管／復元の3段階で説明し、全置換・非暗号化・非同期を同じ領域に示す。

公開後用の本文であるため、公開前のサイトへ転記しない。`preview.js` はloopbackホストだけで準備中バナーを表示する。製品機能の切替やネットワーク送信は行わない。

## 根拠と資料間の扱い

アプリは読取りのみ。参照時HEAD：`fa941f940a0ecb9f79ef046246b36e570ac9212c`。

| 根拠 | 採用した内容・限界 |
| --- | --- |
| `src/screens/BackupScreen.tsx`、`src/features/help/helpContent.ts` | 現行日本語UI名、通常保存の自動V1/V2選択、補助の単一共有、復元の全置換、購入復元は別操作 |
| `src/features/backup/product/`、Revision 5 | 512MiB part、V1単一ZIP上限1GiB、写真64MiB、JSON 8MiB／250,000ノード、検証後の原子確定、空き容量は見積り、未完成フォルダ手動削除 |
| `assets/appstore/v1.3-review/V130_METADATA_FINAL.json` | 登録済み概要／更新内容／審査メモと文言・購入条件を照合。総容量一律保証、自動同期、暗号化は記載しない |
| `assets/appstore/v1.3-review/rc29-device-acceptance.json`、`asc-review-submission-result.json` | 既存V1/R1/R2/G1/G2/B-1の証拠を再利用。Build29最大文字3画面・VoiceOver5項目PASSはユーザー報告。正式v1.2からの更新・その後の再起動保持はUNVERIFIEDのまま |
| アプリ `docs/00_project/PRODUCT_ROADMAP.md` | v1.4のMemory & Travel構想と整合する方向性として掲載。v2.0の「歴史タイムライン」と今回の訪問履歴タイムラインは別物 |
| アプリ `docs/00_project/ROADMAP.md` および古いProduct Roadmapのv1.3節 | Native／Revision 4時点の未実装・承認待ちは履歴。案C実装・最新承認記録より優先しない。カメラAI/OCRなど旧構想を実装済みと扱わない |

### 現行機能と将来構想の境界

- 登録時の日付カレンダーは実装済み。登城予定・訪問履歴の専用カレンダーは構想。
- 現行の城マップ／登録済みフィルター／進捗は実装済み。地域別の新しい可視化やまとめ地図は構想。
- 現行PDFは一件の御城印記録のPDF。旅単位や達成記念PDFは構想。
- 6カード（城巡りカレンダー、登城タイムライン、地図機能の強化、城巡り旅ノート、写真タイムライン、城巡りの達成記録）はすべて「検討中」。既存資料に6件を一括して特定版へ収録する確約はないため、バージョン・期限・提供価格を約束しない。
- iCloud同期、Widget、自動ルート計画は今回の公開予告に含めない。
- 基本記録・写真・地図・バックアップは無料。複数帳・PDFは買い切りプレミアム。日本価格¥800は既存登録情報に合わせ、購入時のストア表示を優先する。課金設定は変更していない。

## 素材

`assets/site-v13/image-manifest.json` に元パス・切出し座標・寸法・容量・SHA-256を記録。

- 登録／詳細／PDF：ユーザー提供ZIP内のv1.3 WebP。
- 地図：既存の実画面入りポスターから画面だけを切出し。元は640px幅なので、高密度表示での精細さには限界がある。
- ヒーロー：既存原本1枚目のiPhone・城の部分を切出し。画像内の画面は継続機能の実画面。
- 360／720px（ヒーロー480／800px）のWebPを用意し、ギャラリーは遅延読込み。原本10枚・ASC登録用20枚・ZIPは変更しない。
- バックアップ画面の新規実機素材は未提供。保存形式の説明図に「アプリ画面ではありません」と明記して代替した。公開必須の不足ではないが、将来追加するなら実際の現行画面を撮影する。
- 実画面素材には旧OS・適用済みJS更新による外観差があり得る注記を付けた。未実装画面を合成しない。

## ローカル確認

プレビュー：<http://127.0.0.1:4173/>（このPC上のみ）。

再生成・静的確認：

```powershell
python -X utf8 scripts/build-v13-site.py
python -X utf8 scripts/verify-v13-site.py
git diff --check
```

HTML原稿は `scripts/build-v13-site.py`、CSSは `style.css`。生成ツールはデプロイしない。Pillowは素材の切出し・リサイズのみ。`preview.js` はローカル注意表示のみ。

サーバー再起動時は別のターミナルで次を実行する（公開用コマンドではない）。

```powershell
python -m http.server 4173 --bind 127.0.0.1 --directory C:/Users/kat/Documents/sengoku-gojoin-site-v13-prep
```

既に同ポートで起動済みなら重複起動しない。停止は起動ターミナルのCtrl+C。今回の背景サーバーPIDは3400で、停止する場合は実行パス／引数を確認してから停止する。

### 検証結果

- `verification.json`：85/85 PASS。5ページのHTML構造、ID、ローカルリンク／アンカー、画像、SEO、別タブ安全属性、将来構想の明示、制約説明、素材SHA、主要文字色コントラスト、ローカル専用JSの5ホスト条件、全参照リソースのHTTPを確認。
- Chrome UIで1440×900、393×852、820×1180を確認し、全ページ長のPNGを保存。320pxでもナビゲーション・本文が折り返すことを確認。
- FAQはタップで展開、Enterで折畳み、フォーカス輪郭を確認。ナビゲーションの「使い方」への移動を確認。
- 主要リンク／FAQは44px以上の最小高さ。拡大を禁止するviewportなし。reduce-motion、本文スキップ、alt、見出し階層、landmarkを実装。
- 実機Safari・サイトのVoiceOver／OS文字拡大は未実施。アプリのVoiceOver PASSをWebサイトの証明へ流用しない。
- プレビューはChrome DevToolsの描画。iPhone実機スクリーンショットではない。
- アプリコード／Native依存／配信設定は変更なし。バックアップの大容量試験は再実行していない。
- 公開中のトップ／サポート／プライバシー／CSSをHTTPで再取得し、いずれも現行mainの内容と一致。App Storeの既存リンクもHTTP 200。結果は `live-readonly-verification.json`。これは公開前の非変更確認であり、新サイトの公開確認ではない。

全体プレビュー：[PC](../previews/v1.3/desktop-full.png)／[スマートフォン](../previews/v1.3/phone-full.png)／[タブレット](../previews/v1.3/tablet-full.png)。
閲覧用縮小版：[PC](../previews/v1.3/desktop-overview.webp)／[スマートフォン分割一覧](../previews/v1.3/phone-contact-sheet.webp)。

公開切替条件とロールバック：[PUBLISH_RUNBOOK.md](PUBLISH_RUNBOOK.md)。
