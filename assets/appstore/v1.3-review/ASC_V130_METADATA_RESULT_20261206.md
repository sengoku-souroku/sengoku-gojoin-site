# v1.3.0 (29) 審査提出前の登録情報更新

後続更新：2026-12-06 14:27:32 JSTにユーザー承認の審査提出を完了、WAITING_FOR_REVIEW。MANUAL・一般公開HOLDを維持。[提出結果](ASC_V130_REVIEW_SUBMISSION_20261206.md)を参照。以下の未提出表記は登録情報更新時点の履歴。

2026-12-06 JST。対象：ASC `6801572125`／正式bundle `com.kimoto.sengoku.gojoinbook`。審査提出は行っていない。

後続更新：ユーザー承認のサポート整合性修正を公開済み。以下のNO-GOは修正前の履歴で、現在の提出推奨と未検証の境界は [最終監査](V130_FINAL_PRE_SUBMISSION_AUDIT_20261206.md) を参照。

## 完了した作業

| 項目 | 保存・再取得結果 |
|---|---|
| このバージョンの最新情報 | v1.3のバックアップ・自動分割・ヘルプ・戻るUI・DD-18を反映。263文字 |
| 概要 | 既存の城情報・PDF・買い切り説明を維持し、手動バックアップ、全置換、購入の復元との違い、非暗号化、容量条件を追加。1,222文字 |
| 審査メモ | v1.3.0 (29)用へ更新。日本語UIの操作順、無料Backup／Restore、512MiB単位の分割とフォルダ一式、全置換、StoreKit購入状態の除外、OTA表示条件を明記。3,172文字 |
| 審査連絡先 | 既存メールをユーザーが「正しい」と確認。変更なし。連絡先の実値はリポジトリに保存しない |
| 年齢レーティング | v1.3用の未回答 `sharedLocation`／`datingAndRelationships` をともにfalseへ更新。結果4+をAPIとASC画面で確認 |
| 画像 | 2サイズ各10枚、全20枚COMPLETE。前回登録からID・順序・MD5不変 |
| Build／公開方法 | 1.3.0 (29)、VALID、手動リリース維持 |
| ASC状態 | PREPARE_FOR_SUBMISSION。審査用への追加・審査提出・リリースなし |

保存した原稿は [`V130_METADATA_FINAL.json`](V130_METADATA_FINAL.json)。API再取得値と全テキスト一致を確認。未変更のローカライズ欄（キーワード・URL・販促テキストなど）と、審査メモ以外の連絡先／サインイン設定も保持した。

機械検証：[`asc-metadata-verification.json`](asc-metadata-verification.json)。概要・最新情報・メモのSHA-256を含む。ASC画面を再読み込みしてv1.3の文言と保存ボタン無効（未保存差分なし）を確認した。

## 実装との照合

製品source `dbbf388`（アプリ側は変更なし）を確認した。

- `src/screens/BackupScreen.tsx`：主操作「バックアップを作成」、補助の「共有・AirDropを使う」、単一ファイル共有、ファイル／フォルダ選択、全置換確認、処理中制御。
- `src/features/help/helpContent.ts`：無料／プレミアムの区別、手動保存、自動同期ではないこと、非暗号化、購入状態除外、全置換対象、ローカルコピー案内、写真64MiB・JSON条件。
- `src/features/backup/product/folderFormat2.ts`：512MiB単位の写真payload分割。特定の総容量保証は追加していない。
- `src/screens/PremiumScreen.tsx`、`src/features/premium/config/premiumProducts.ts`、`eas.json`：既存の買い切りPremium Lifetime、PDF／複数帳、購入の復元。新規IAP、サブスクリプション、価格変更なし。
- `src/screens/SettingsScreen.tsx`、`app/_layout.tsx`：日本語の「バックアップ / 復元」「ヘルプ・使い方」「プレミアム機能」と導線一致。
- `src/screens/CastleMapScreen.tsx`：城の位置を表示する地図。利用者同士の現在地共有、交際・チャット・ソーシャルフィードではない。

準備文案の「Retain ... instructions」という編集者向け指示は審査メモに入れず、実際の商品ID・買い切り・StoreKit復元手順として記述した。初回／オフラインではembedded UIになること、既存互換OTAをオンライン取得後に再起動する表示条件も記載済み。新OTAは配信していない。

## 年齢レーティング

編集対象appInfoは `6daa7664-dbc4-4a31-9ffd-3a8bd4bf6e23`（提出準備中）。公開版の別appInfo `73fb6fbb-9a89-4f09-8505-37f1c7dde66d` は変更していない。

[Appleの定義](https://developer.apple.com/help/app-store-connect/reference/app-information/age-ratings-values-and-definitions)では位置共有は利用者の現実の位置を他者へ共有する機能であり、城の地図表示とは異なる。個人用写真・記録とOS共有シートは、アプリ内のソーシャル配信・チャット機能ではない。[API 4.6.1](https://developer.apple.com/documentation/appstoreconnectapi/app-store-connect-api-4-6-1-release-notes)で追加された2つのBooleanへfalseを保存した。

既存の他回答は変更なし。必須の機能・頻度設問に未回答は残っていない。`kidsAgeBand`（Kids未指定）、韓国RCN、任意の年齢適合性URLのnullは、この日本向け4+アプリでは未回答必須設問を意味しない。ASCの新設問回答を促す案内も消え、4+（172地域）、ブラジル一般、韓国全年齢、ベトナム00+の結果を画面で確認した。配信地域を拡張したものではない。

## v1.2.0の保全

登録更新前の公開版情報を [`asc-v120-preserved.json`](asc-v120-preserved.json) に保管。v1.2.0の説明・最新情報・キーワード・URL・販促文、Build27、手動リリース、全画像のID／順序／MD5を保存後に再比較して不変。

公開版の審査詳細と年齢申告も更新前後で不変。連絡先を含む原始スナップショットはローカル一時領域だけに保管し、公開Gitへ含めていない。v1.3の概要・最新情報、審査メモ、未回答2項目の3リソースだけを変更した。

## 未解決事項と判定

**現時点の審査提出推奨：NO-GO。ASC内の今回の作業は完了したが、公開サポートURLの旧説明を整合させる必要がある。**

2026-12-06に [公開support.html](https://sengoku-souroku.github.io/sengoku-gojoin-site/support.html) をHTTP 200で取得。「現在、アプリ内のバックアップ・復元機能はありません。」がアプリ削除／機種変更のFAQに残り、今回保存したv1.3概要・実機機能と矛盾する。バージョンを明記したv1.2／v1.3別の案内にすれば、現行ユーザーも誤誘導せず解消できる。v1.3対応のサポート・ガイドは準備ブランチにあるが、今回はmain merge・公開禁止のため公開側は変更していない。これはASCによるエラー検出結果ではなく、Codexの提出前整合性に関する推奨である。

公開privacy.htmlもHTTP 200。既存のApple Maps／StoreKit／EAS Updateと非関連付けインストールIDの説明を確認。プライバシー申告や価格・配信地域は変更していない。現在の実機未検証リスクに対するHuman Approval Bの既存承認も変更しない。

残作業は、別途許可された時点で公式サポート文書のv1.3案内を公開・確認し、その後ユーザーが審査提出を判断すること。新Build、OTA、既存大容量試験の再実行は今回の登録情報更新には不要。

「審査用に追加」ボタンを押す検証は行っていないため、その段階でのみ実行されるApple側の提出チェックまでは保証しない。Build29のVALIDや今回の保存成功を、審査承認・公開承認とは扱わない。

**EAS Build 0、OTA 0、価格変更0、審査提出0、リリース0、公式サイトmain merge／Pages公開0。**
