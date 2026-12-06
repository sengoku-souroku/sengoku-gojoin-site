# v1.3.0 App Store Connect画像登録・最終点検

2026-12-06 JST。対象：`prep/v1.3-site-20261205`。4・9枚目の局所補修と登録のユーザー承認後の結果。

追記：本書は画像登録時点の記録です。その後、概要・最新情報・審査メモと年齢設問を更新し、連絡先のユーザー確認も完了しました。現在の提出準備状況は [登録情報更新結果](ASC_V130_METADATA_RESULT_20261206.md) を参照してください。

## 結果

**画像登録完了。審査未提出・一般公開なし。**

- 戦国創録 御城印帳／Apple ID `6801572125`／`com.kimoto.sengoku.gojoinbook`／Team `KC436RJ8P2`。
- v1.3.0日本語下書き `986e8939-5091-4fa8-a7d1-d779b9bf7953`：`PREPARE_FOR_SUBMISSION`、`MANUAL`、添付Build29 `VALID`。
- 1206×2622px・1284×2778pxを各10枚、計20枚、01〜10順に登録。全件 `COMPLETE`、処理エラーなし。容量・MD5・寸法・掲載順を照合。
- 公開中v1.2.0 (27)のバージョン、Build、ローカライズ情報、画像set/asset ID・順序・チェックサムは登録前後で不変。
- ASC画面を再読み込みし、v1.3.0「提出準備中」と中型枠「アプリスクリーンショット数：10／10」、新画像を確認。
- Apple処理済み中型10枚をフルサイズで再取得し、アップロード原稿と全画素一致を確認。
- EAS Build消費0、OTA0。審査提出、リリース、公式サイトmainへのmerge、Pages公開なし。

[登録結果JSON](asc-registration-result.json)／[Apple処理後の画素照合](asc-processed-pixel-check.json)／[Apple処理後の10枚一覧](asc-processed-contact-sheet.png)。

[ASC v1.3.0画面](https://appstoreconnect.apple.com/apps/6801572125/distribution/ios/version/inflight)。

## 画像点検

| 項目 | 結果 |
|---|---|
| 原本10枚 | 上書きなし。元SHA-256と一致 |
| 完成画像 | RGB PNG、アルファなし。1206×2622px、10枚 |
| 順序 | 01〜10。元の順序を維持 |
| 金色の雲・水墨画・コピー・iPhone本体 | 許可した画面領域外は原本と全画素一致。位置移動なし |
| 新画面 | 2・4・7・8・10だけコード合成。戻るchevron・文字の重なりを目視確認 |
| 4のDynamic Island | 原本由来の右端欠けを承認済みの局所補修で修正 |
| 9の上部 | 原本由来の灰色帯・四角い継ぎ目・重複Islandを承認済みの範囲だけ補修。本文・写真・装飾は保持 |
| 1・3・5・6 | 原本とファイル単位で同一 |
| 4・10の画質 | 提供素材は706×1536px由来。合成先画面幅671px／649pxでは元情報をさらに引き延ばしていない。元素材以上の細部は保証しない。AI描き直しなし |

補修前後・参照素材は `final-check-proposals/` に保持。proposal-integrity.jsonのPROPOSED表記は承認前の履歴。現在の状態は本記録と登録結果JSONが正。

[独立監査](independent-audit.json)：全10枚PASS、装飾領域変更画素0。[最終原稿一覧](contact-sheet.png)／[画面端確認](screen-edge-check.png)。

## サイズと登録方法

[Apple公式のScreenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/)とASC実画面を確認。PNG/JPEG、透過なし、各デバイスサイズ最大10枚。中型Dynamic Island枠は1206×2622pxを受け付ける。

API調査で下書きには中型10枚のほか大型の旧1284×2778px画像7枚が引き継がれていると判明。旧画面を残さないため大型10枚も作成して両枠を更新した。大型版は1278×2778pxへ比率保持で拡大し、左右の端の画素列を各3px延長。トリミング・非等方の引き伸ばしなし。元／出力SHA-256は `../v1.3-upload-1284x2778/verification.json`。

既存監査IPAを再確認：正式bundle、version1.3.0、Build29、MinimumOSVersion15.1、非免除暗号化false、`UIDeviceFamily=[1]`。iPhone専用のため今回iPad画像不要。

[公式APIのアップロード手順](https://developer.apple.com/documentation/appstoreconnectapi/uploading-assets-to-app-store-connect)に従い、既存EAS保管ASC鍵をメモリ上で利用。予約→指定先送信→MD5付きcommit→処理完了→順序照合。認証鍵・JWTはリポジトリへ保存していない。新しい認証情報・権限は作成していない。

最初の1画像送信後、読み取り専用の親relationship GETが403になったため停止。対応する子一覧GETへ直してチェックポイントから再開し、送信済み画像は再送しなかった。計20画像を各1回作成・送信。旧17画像の削除対象が公開版と共有されていないことを事前照合し、v1.3下書きだけを更新。使用した旧スクリーンショットAPIはdeprecated表記があるが、この下書きでは成功。別のasset管理方式への移行は今回行っていない。

## 登録情報の確認（画像以外は変更なし）

| 項目 | 現状／提出前の残作業 |
|---|---|
| Build | 1.3.0 (29)、ASC ID `89099269-a0eb-4405-911b-9a4d99f8f15f`、VALID、下書き選択済み |
| 更新内容・概要 | v1.2.0の文章を継承。Backup／Restore・自動分割・UI改善のv1.3文案へ更新が必要 |
| 審査メモ | 旧版の説明。全置換・手動バックアップ・フォルダ一式・OTA適用時のUI再現条件を含むv1.3案が必要 |
| 文案 | [V130_METADATA_DRAFT.md](V130_METADATA_DRAFT.md)。ASC未反映 |
| 審査連絡先 | 既存値保持。メールのドメイン表記が通常のiCloud表記と異なるため本人確認が必要。推測で修正していない |
| サインイン | 不要。既存設定維持 |
| プライバシー | 公開済み申告：ユーザーに関連付けられないデバイスID／アプリの機能。EAS UpdateのインストールID利用の説明と整合。変更・再公開なし |
| URL | [Privacy](https://sengoku-souroku.github.io/sengoku-gojoin-site/privacy.html)／[Support](https://sengoku-souroku.github.io/sengoku-gojoin-site/support.html) |
| 配信・価格 | 日本のみ1地域。無料＋既存買い切りPremium。変更なし |
| 公開方式 | 手動リリース。変更なし |
| 年齢制限 | 既存4+。位置共有・出会い関連の新設問案内あり。提出前に回答要否を確認。回答済みとは扱わない |
| 中国向け案内 | ASCの一般注意。現在は日本のみ配信。地域追加・申告操作なし |
| 公式サイト | 準備ブランチにv1.3文書あり。main未反映。今回merge・Pages公開しない |

## Build29とUI更新

IPA source `24070ab`。既存JS更新source `0b5fc79`、Update ID `01a24664-6b8a-73d1-a291-5a7b38823718`（runtime1.3.0／production）。新ヘルプ・白背景の戻るボタン等はこの既存更新に含まれる。

初回・オフラインではembedded UIになる場合があり、オンライン起動後の次回起動で更新が適用される。審査メモに再現条件を明記する必要がある。今回は新OTAなし。

## 次の判断

1. ユーザーが登録画像一覧とv1.3登録文案を確認する。
2. 更新内容・概要・審査メモ、審査連絡先、年齢設問、公式サイト反映のタイミングを確定する。
3. 別途承認後にのみ審査提出へ進む。

**画像登録は完了。審査提出・一般公開は未承認のためNO-GO。**
