# v1.3.0 (29) サポート公開・審査提出前最終監査

**最新状態：ユーザーの明示承認後、2026-12-06 14:27:32 JSTに審査提出済み。WAITING_FOR_REVIEW、Build29 VALID、MANUAL維持。一般公開HOLD。** [提出結果](ASC_V130_REVIEW_SUBMISSION_20261206.md)を参照。解除条件は更新保持・更新後再起動の実機PASS、またはユーザーによる明示的延期承認。以下の未提出・審査提出0等は提出前監査の履歴。

2026-12-06 JST。**審査提出の技術的推奨：GO。審査提出・アプリ一般公開は実行していない。**

同日・最新ユーザー報告：Build29の最大文字サイズは全3画面PASS、VoiceOverは全5項目PASS、問題なし。正式版からの更新保持・その後のiPhone再起動保持はUNVERIFIEDと確定。今回の受入結果は [`rc29-device-acceptance.json`](rc29-device-acceptance.json) に記録。機種・iOS版・試験日時・個別ログは未提示で補完していない。

前回NO-GOの理由だった公開サポートの無条件な「バックアップ機能なし」を解消した。今回新たなアプリ修正・Build・OTA・大容量実機再試験は不要。GOはユーザーに代わる提出／公開の承認ではない。

## 公開した範囲

公開commit：`a88f7874e6b0dffe51d3bef714f221f8e511e6d8`。旧main `f18dc6a` を起点に専用worktreeで作業し、**support.html・privacy.htmlの2ページだけ**をmainへfast-forward pushした。`prep/v1.3-site-20261205`全体をmergeしていない。

| ファイル | 変更 |
|---|---|
| support.html | v1.2.0以前／v1.3.0以降を分離。現在一般公開中は1.2.0、1.3.0は公開準備中と明記。削除・機種変更・購入復元・外部送信のFAQを整合。手動保存、V1/V2自動選択、フォルダ一式、全置換、購入状態除外、非暗号化、容量・provider・中断後の注意を追加 |
| privacy.html | 公開準備中の注記と更新日。ユーザーが選んだ保存先への手動バックアップ、自動同期ではないこと、外部コピー・全置換・非暗号化の説明を追加。既存のApple／Expo通信と非関連付けIDの説明は保持 |
| index.html・style.css・既存画像 | Git差分なし。トップのVersion1.2.0配信中を維持。新しい販促画像やv1.3全面刷新は公開していない |

公開HTMLは日本語3ページのみ。多言語の対応漏れはない。v1.3向けguide.htmlや新規画像の追加公開もしていない。

## 公開確認

- [サポート](https://sengoku-souroku.github.io/sengoku-gojoin-site/support.html)／[バックアップ案内](https://sengoku-souroku.github.io/sengoku-gojoin-site/support.html#backup-v13)
- [プライバシー](https://sengoku-souroku.github.io/sengoku-gojoin-site/privacy.html)
- [トップ](https://sengoku-souroku.github.io/sengoku-gojoin-site/)

GitHub Pagesのbuildは対象commitで `built`、errorなし。03:00:40 UTC（12:00:40 JST）に本番URLを再取得し、3ページともHTTP200・公開commitのGit blobと全バイト一致。トップも元の内容を維持した。

静的検証：HTMLの閉じタグ・重複ID、相対リンク／画像参照40件、フラグメントを確認。公開先の内部URL・画像・CSS 11件と、App Store／Apple Privacy／Expo Privacyの外部3リンクがすべてHTTP200。従来の無条件な否定文は存在せず、v1.2.0以前の制約に限定した説明だけが残る。

Chromeで公開support/privacyを表示し、見出し・注記・本文・リンクを確認。サポートは通常幅とiPhone16設定393px幅で注記・手順の折り返し、はみ出しのないことを目視確認。これはデスクトップChromeでの表示確認であり、iPhone Safari実機試験のPASSにはしない。レイアウトやCSS自体は変更していない。

証拠：[`published-support-verification.json`](published-support-verification.json)、[`support-site-static-check.json`](support-site-static-check.json)。

## 最終監査

| 項目 | 結果／根拠 |
|---|---|
| Build | ASCで1.3.0 (29)、`89099269-a0eb-4405-911b-9a4d99f8f15f`、VALID、期限切れfalse、非免除暗号化falseを新たにGET確認 |
| 選択状態 | v1.3.0のbuild relationshipが上記Build29。別版／隔離アプリではない |
| ASC状態 | PREPARE_FOR_SUBMISSION。審査用への追加・審査提出なし |
| メタデータ | 概要・最新情報・審査メモを最終原稿と再照合し一致。日本語UI・無料Backup／Restore・既存買い切り条件と整合 |
| スクリーンショット | 2サイズ各10枚、全20枚COMPLETE。ID・順序・MD5が前回登録証拠と一致 |
| 年齢 | 4+。位置共有・出会い／交際はfalse。任意／対象外のKids・韓国RCN等のnullを未回答必須項目と誤認しない |
| 連絡先 | 前ターンでユーザー確認済み。現在も既存値と一致。姓名・電話・メールが存在し、サインイン不要。連絡先の実値はGitへ保存しない |
| 審査メモ | 3,172文字。手動保存、512MiB分割、全置換、購入復元との違い、64MiB超拒否、provider回避、OTA初回表示条件を記載済み |
| App Privacy | ASC公開済み画面でデータタイプはDevice ID 1種、ユーザーに関連付けない／アプリの機能を確認。開発者へのユーザー記録・写真の自動収集なし、Apple Maps／StoreKit／EAS Updateの利用と整合。申告変更なし |
| 価格 | ASCの価格スケジュールから日本JPY0を確認。Premium LifetimeはNON_CONSUMABLE、APPROVED、JPY800。自動更新契約や新規IAPなし。価格変更なし |
| 配信先 | Japanのみ（175地域中1）。地域追加なし |
| リリース | MANUALを再確認。承認後の自動一般公開にはしていない |
| URL | ASCのsupport URL、appInfoのprivacyPolicyUrlは今回確認した正式Pages URL。どちらもHTTP200・v1.3の機能と整合 |
| 現行v1.2 | ASCの登録情報、Build27、画像ID・順序・MD5、審査詳細、公開版の年齢申告が保存済み基準と一致。アプリコード／配信／課金設定は変更なし。サイトもv1.2の案内を保持 |
| アプリ側 | source `dbbf388`、working tree clean。DB v6、写真管理、V1/V2、上限、Native依存に変更なし |

証拠：[`asc-final-review-audit.json`](asc-final-review-audit.json)、[`asc-metadata-verification.json`](asc-metadata-verification.json)、[`V130_METADATA_FINAL.json`](V130_METADATA_FINAL.json)。今回のASC監査はGET専用で、更新処理は行っていない。

## 既存試験と未検証の境界

実機PASSはユーザーによる確定報告とアプリ側の `docs/07_testing/V1_3_RC_FINAL_AUDIT_AND_APPROVAL_B.md` を根拠に再利用する。元ログが今回提示されていない箇所を、新たに自分がログ検証したとは扱わない。

| 項目 | 扱い |
|---|---|
| V1・G1/G2・戻る・DD-18 | 既存の実機PASSを維持。再試験なし |
| R1 | iCloud Drive未取得V2の復元・既存保護・写真一致PASS。全provider／未取得V1へ拡張しない |
| R2 | 約1.2GiB／30記録／291写真／3part、自動V2作成・再復元・再起動保持、欠損拒否、warning0の実機PASS。3GiBホスト試験と混同しない |
| B-1 | 背景取消のデータ保護・内部ログ確認完了というユーザー報告を維持 |
| 低RAM・peak、実OS強制終了、読み取り専用provider | UNVERIFIED。Human Approval Bで延期を受容済み。全端末・任意容量の保証はしない |
| 正式v1.2.0からRCへの上書き更新・写真保持 | **UNVERIFIED（ユーザー確定）**。隔離版の上書きPASSやDB v5→v6ホストPASSを、この実機結果へ格上げしない |
| 正式版から更新後のiPhone再起動保持 | **UNVERIFIED（ユーザー確定）**。R2の復元後再起動PASSとは別 |
| RC29の最大文字サイズ | **実機PASS：全3画面**（御城印編集・Backup／Restore・ヘルプ）。ユーザー報告。既存PASSを再試験する必要なし |
| RC29のVoiceOver | **実機PASS：全5項目**。ユーザー報告、問題なし。未提示の個別ログや全OS保証を補わない |

Human Approval Bの正式受容条件は `docs/08_release/V1_3_RC_LOCAL_PREPARATION.md` と会話の承認を参照。写真64MiB超は全件拒否、容量見積りは非予約、不完全フォルダは確認後手動削除、iOS15.1以上維持、自動分割であって総容量保証なし、という制約を今回の文書にも反映した。

## 判定と停止点

**審査提出の準備はGOを推奨する。** 既知のサイト不整合は解消され、Build・選択・登録情報・画像・年齢・購入・privacy・URL・手動リリースに、審査提出を止める新たな不備は見つからなかった。Backup／Restoreの共通安全経路を変更していないため、受入済み大容量試験のやり直しや追加Buildは不要。

**一般公開は引き続きHOLD。** 正式版からの更新保持と更新後再起動は、ユーザーによりUNVERIFIEDと確定した。従来の公開前必須受入が未完了であり、公開前の阻害事項として残す。これは確認済みのデータ消失不具合を意味せず、追加改修・新Buildを直ちに要求するものでもない。

DB v6は空の写真管理2テーブルのCREATEのみで、既存行や写真を移動しない。既存 `V1_3_RC_FINAL_AUDIT.json` の `populatedV5HostCheck` は、記録2・写真2・帳1・wishlist1・購入cache入りv5に対し、移行途中の注入失敗でrollback、再試行、写真SHA保持、旧絶対URIの解決、cold reopenをPASSしている。正式bundle・Team・DB名・保存先の維持も既存IPA／ソース監査で裏付けられる。一方、iOSの実インストール・container更新・既存DB／WAL／写真参照・更新後再起動まではホスト試験で代替できない。

したがって、**手動リリースを維持した審査提出はGO、一般公開は更新受入未完了でHOLD**を推奨する。Human Approval Bの既存延期対象には正式版更新経路を含めておらず、勝手に受容済みとしない。①だけを専用テスト端末で確認するか、延期するなら別途明示判断が必要。今回PASSした文字拡大・VoiceOver、既存V1／R1／R2等の再試験は不要。ユーザーの実データやQA保持状態を危険にさらす操作は行わない。

Appleの「審査用に追加」／提出時だけに実行される最終validationは未実施。Appleの審査承認や今後の追加照会がないことは保証しない。既存OTAは審査員だけの挙動切替ではなく、runtime1.3.0／productionへの共通配信で、初回／オフラインのembedded UIとオンライン取得後のUI差を審査メモに記載済み。

今回の許可はサポート整合性修正の公開まで。**審査提出0、アプリ一般公開0、EAS Build0、新OTA0、課金変更0。** ユーザーによる次の判断を待つ。
