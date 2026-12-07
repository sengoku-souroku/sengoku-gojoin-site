# v1.3.0公式サイト 公開候補の確定

2026-12-06確定。**公開候補：commit `5a67fa4`（`5a67fa46b47b78daf5d8a01f3b514a275cf6a746`）／branch `prep/v1.3-site-20261205`。**

確定時（2026-12-06）は公開承認ではなく、アプリの一般公開承認まで切替を保留していた。**2026-12-07に承認を得て公開した（下記「公開結果」）。**

## 公開結果（2026-12-07）

**公開済み。** ユーザーがv1.3.0の一般公開とサイト公開切替を承認（2026-12-07）。App Storeでv1.3.0の配信開始を確認した後に切り替えた。

| 項目 | 結果 |
| --- | --- |
| アプリ手動リリース | 2026-12-07 21:43:34 JST、ASC `READY_FOR_SALE` |
| App Store配信確認 | 21:47:01 JST、iTunes lookup（jp）が `1.3.0`、App Storeページも「バージョン1.3.0」 |
| 公開用commit | `8308257`（main `a88f787` から作成し、`5a67fa4` の17ファイルのみ取り込み。取り込み時のSHA-256 17/17一致） |
| 切替前のローカル検証 | 公開用ツリーを配信して実描画635/635 PASS、ローカルリソース17件・ページ内リンク切れ0 |
| main反映 | fast-forward `a88f787` → `8308257`（21:47:25 JST）。force push・履歴変更なし |
| GitHub Pages | built（21:47:54 JST） |
| 公開URLのSHA-256 | **17/17一致**（画像は `image/webp` で配信） |
| 公開サイトの実描画 | **635/635 PASS**（5ページ×320/375/393/430/820/1440、[layout-live-verification.json](layout-live-verification.json)）。ローカル確認用の告知は非表示 |
| リンク・導線 | 5ページ・ルートURLがHTTP 200。App Store（`apps.apple.com/jp/app/id6801572125`）、Expo・Appleのプライバシーへのリンクが応答200 |

公開後も未検証：実機iPhone Safari、サイトのVoiceOver（UNVERIFIED）。TOPボタンの一時的な重なりは既知の軽微な制約のまま。アプリ側の正式v1.2.0からの直接更新保持・更新後再起動保持はUNVERIFIED（ユーザー延期承認）。

ロールバックが必要な場合は [PUBLISH_RUNBOOK.md](PUBLISH_RUNBOOK.md) に従い、`8308257` を通常のrevertで戻す（force pushは使わない）。v1.3.0は既に配信中のため、旧サイトに戻す場合もバージョン案内は公開状況に合わせる。

## 判定（確定時）

| 項目 | 状態 | 根拠 |
| --- | --- | --- |
| 最終目視確認（デザイン・文章・情報設計・ナビゲーション） | **PASS**（ユーザー確認、2026-12-06） | 修正後のスマートフォン中段・メニュー展開・320px幅ページ末尾の画像を確認し、表示幅の不具合解消を確認。[LAYOUT_FIX.md](LAYOUT_FIX.md) |
| 自動検証 | **774/774 PASS** | 実描画レイアウト635/635、サイト静的検証115/115、ナビゲーション24/24 |
| 実機iPhone Safari | **UNVERIFIED** | Chromeのモバイル表示による確認のみ。実機PASSとは扱わない |
| サイトのVoiceOver | **UNVERIFIED** | 同上 |
| 追加のデザイン変更・機能追加 | なし | 確定後の変更は不要とユーザーが判断 |

自動検証の内訳と実行方法：

```text
python scripts/serve-preview.py --port 4174
node scripts/verify-site-layout.cjs --port 4174      # 635/635（5ページ×320/375/393/430/820/1440）
python -X utf8 scripts/verify-v13-site.py --port 4174  # 115/115（実描画結果とstyle.cssのSHA-256一致を含む）
node scripts/verify-site-navigation.cjs              # 24/24
```

結果：[layout-verification.json](layout-verification.json)／[verification.json](verification.json)。

## 既知の軽微な制約

- **TOPボタンの一時的な重なり：** TOPボタンはレイアウト幅を確保しない固定配置の重ね表示。スクロール途中では本文やリンクの右端に一時的に重なることがある（320px幅のフッター「更新履歴」、430px幅の使い方ページ「プライバシー」など）。完全に隠れるリンク・操作は0件、ページ末尾では何も覆わず、スクロールを続ければ離れる。1280px以上ではコンテンツ外側に表示され重ならない。メニュー展開中とページ上部（640px未満）では表示しない。対応は不要と判断し、既知の制約として記録する。
- 実機Safari・VoiceOverの確認は上記のとおり未実施。

## 公開対象ファイル（候補commit時点）

公開時はこの17ファイルのみを取り込む（[PUBLISH_RUNBOOK.md](PUBLISH_RUNBOOK.md)）。機械可読版：[release-candidate-files.json](release-candidate-files.json)。SHA-256はcommit内のblob内容。mainとの比較は記録時点の公開main `a88f787` に対するもの。OGP画像 `assets/screens/home.jpg` はmainに存在し、変更しない。

| ファイル | main `a88f787` との関係 | バイト | SHA-256 |
| --- | --- | ---: | --- |
| `index.html` | 変更 | 19,860 | `15e199b31f5e64b0c0da30ed59354761da3e3a0c27e2d19198397a787675262b` |
| `guide.html` | 新規 | 12,648 | `fae77d3c2221d767ba0e21396d51e4f23662eb84858e2898036fbd2863e83f75` |
| `support.html` | 変更 | 14,306 | `e4a11d1f1737c762bb4492fcb1de15bd6a3f6ed5cf8a53dc6636eda3994acc29` |
| `changelog.html` | 新規 | 6,323 | `c6450d2c4c53790099dd6872ddc20c0933dd86e0b0a6af1bd2ca5df195c80684` |
| `privacy.html` | 変更 | 15,441 | `097551ce8a3c2a5a571e38317d9bfe4a760d9091d0fd2e5407582a5d8b3021ab` |
| `style.css` | 変更 | 20,007 | `59b7e44462f3d7859d7e26feaa0f00c75180e1a805b98e593c5f1f848f531b37` |
| `preview.js` | 新規 | 297 | `29c32c601ce2dba1f5aa77816eadeadc9fa1032e8b32ab049207c1f6ee95f8bd` |
| `navigation.js` | 新規 | 3,840 | `f52e65b215f3b219129e1db1f5c134dd29432a43114d5b6919ff5690d7ada6c1` |
| `assets/site-v13/entry-360.webp` | 新規 | 20,596 | `2272436959fe669e19240d99151faf50ccea08d6e858077562a66beeee746725` |
| `assets/site-v13/entry-720.webp` | 新規 | 51,748 | `365ad4e62026ee6e36a81aa541bdf3671ec57f6dc07bfd4213ba0e0e51e9c53b` |
| `assets/site-v13/detail-360.webp` | 新規 | 30,426 | `1f1f38ce9b02ce657e6d5705b1f585009eb8c1fc4644c71048105e050003018a` |
| `assets/site-v13/detail-720.webp` | 新規 | 78,438 | `e31f16614f91f4ecc606d19a560629a4930a7ebfb94fef6e0ffffda82b820621` |
| `assets/site-v13/pdf-360.webp` | 新規 | 23,118 | `b63d1ab591b99247fa54075b3f24e942b62312eca9c549301b2abc579d38fe18` |
| `assets/site-v13/pdf-720.webp` | 新規 | 53,264 | `277c5599e9ce7da67b76f1e3cc090c2b36d2c546c213e93dc07893d77c9ebccf` |
| `assets/site-v13/map-360.webp` | 新規 | 47,744 | `cc25ae9e350785b9ed59979b564c74d92755e18bef06a04337ca3936e30951d5` |
| `assets/site-v13/map-720.webp` | 新規 | 108,344 | `a24ee969c8f17eed1e28fab35a84fac49a0a323b8948103926aaba9c1bb87fe7` |
| `assets/Download_on_the_App_Store_Badge_JP_RGB_blk_100317.svg` | 同一 | 9,880 | `988fe0a48015c5a56dac88172487a1f5cda96340b34d80fd94312d02e9f67865` |

`docs/`、`scripts/`、原本画像、審査資料、`docs/previews/` は公開対象外。

この記録のcommit以降も、上記ファイルは `5a67fa4` から変更しない。変更が必要になった場合は公開候補を取り消し、再検証・再確認のうえ改めて確定する。

## 公開切替の前提（2026-12-07にすべて充足）

1. Appleの審査承認と、v1.3.0の手動リリースへのユーザー承認。
2. 正式v1.2.0→v1.3の実機更新保持・更新後再起動保持のPASS、またはユーザーの明示的な延期承認（現在UNVERIFIED、一般公開HOLD）。
3. v1.3.0がApp Storeで取得可能になったことの確認。
4. サイト公開切替へのユーザーの別途承認。

## 現在の状態（2026-12-07）

アプリ：v1.3.0 (Build29) App Storeで配信中。サイト：`main` `8308257`（v1.3.0版）を公開中。Pages設定（main / root）は未変更。新Build・OTA・再審査 0回。
