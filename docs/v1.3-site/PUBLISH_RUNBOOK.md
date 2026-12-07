# 公開切替・ロールバック手順（2026-12-07 実行済み）

**実行結果：** App Storeでv1.3.0の配信開始を確認後、main `a88f787` → `8308257` に切り替えた。公開URLでSHA-256 17/17一致、実描画635/635 PASS。詳細は [RELEASE_CANDIDATE.md](RELEASE_CANDIDATE.md)。以下は手順の記録。

## 公開前の条件

1. Apple審査承認とv1.3.0の手動リリースについて、ユーザーが別途承認する。
2. 正式v1.2.0→v1.3の実機更新／再起動保持のPASS、またはユーザーの明示的な延期承認を得る。現在UNVERIFIEDで一般公開HOLD。
3. App Storeで対象地域からv1.3を取得可能になったことを確認する。審査提出だけではサイトを切り替えない。
4. このサイト案の原稿・画像・将来構想の掲載とPages公開にユーザーが別途承認する。

公開候補は `5a67fa4` で確定済み（最終目視確認PASS、自動検証774/774 PASS、実機Safari／VoiceOverはUNVERIFIED）。対象ファイルとSHA-256は [RELEASE_CANDIDATE.md](RELEASE_CANDIDATE.md)。**アプリの一般公開承認前に、以下の切替を行わない。**

## 差分を限定して公開する

現在のPagesは `main / /` を参照する。準備ブランチをそのままmainへ丸ごとmergeしない（原本・審査証拠等を含むため）。

1. 最新mainを取得し、現行公開commitを記録して、そこから公開用ブランチを作る。
2. 公開候補 `5a67fa4` から、次のファイルだけを取り込む。取り込み後、各ファイルのSHA-256が [release-candidate-files.json](release-candidate-files.json) と一致することを確認する。
   - `index.html`、`guide.html`、`support.html`、`changelog.html`、`privacy.html`
   - `style.css`、`preview.js`、`navigation.js`
   - `assets/site-v13/` のWebP（manifestは必要なら同梱）
3. 既存のApp Storeバッジと `assets/screens/home.jpg`（OGP）がmainにあることを確認する。
4. 原本、審査資料、docs/previews、生成スクリプトを公開差分に含める必要はない。新規外部通信・アプリ変更・価格変更を加えない。
5. mainとの差分、リンク、ローカルプレビュー、現行プライバシーの維持を再確認する。新しいmain変更があれば手動で整合させる。
   公開用ファイルでローカルプレビューを起動し、`node scripts/verify-site-layout.cjs --port 4174` → `python -X utf8 scripts/verify-v13-site.py --port 4174` → `node scripts/verify-site-navigation.cjs` がすべてPASSすることを確認する（実描画の幅・左右余白・横はみ出し・メニュー・TOP操作を6画面幅で実測）。
6. 許可を得た公開差分だけをmerge／pushし、Pages完了後に実URLからHTML・画像・App Storeリンク・FAQを再取得する。
7. loopback以外では準備バナーが表示されないこと、v1.3取得可能で本文と矛盾しないことを確認し、公開commitと日時を記録する。

2026-12-07に上記を実行した。公開元branch・Pages設定は変更していない。公開サイトの実描画は `node scripts/verify-site-layout.cjs --base https://sengoku-souroku.github.io/sengoku-gojoin-site` で確認できる。

## ロールバック

- 公開直後のCSS／レイアウトの問題は、公開commitの変更範囲を確認し、通常のrevertまたは修正commitで戻す。force-pushや履歴resetは使わない。
- v1.3一般公開後に `a88f787` の全HTMLへそのまま戻すと「現在v1.2／v1.3準備中」に戻ってしまう。旧レイアウトを使う場合も、バージョン案内・新バックアップ手順・プライバシーは公開状況に合わせて維持する。
- 画像だけの不具合なら対象画像／参照だけを戻す。アプリや利用者DBのrollbackは行わない。
- 戻した後もPagesの成功と実URLを確認し、理由・影響・commitを記録する。

## 状態（2026-12-07）

v1.3.0一般公開済み。サイトはmain `8308257` で公開中。EAS Build・OTA・再審査・課金変更・v1.4実装なし。
