# v1.3.0 (29) 審査提出完了

**2026-12-06 14:27:32.512 JST、Appleが審査提出を受け付けた。再取得状態：WAITING_FOR_REVIEW（審査待ち）。一般公開はHOLD。**

ユーザーの明示承認に基づき、既存Build29をApple公式App Store Connect APIで提出した。新しいEAS BuildやEAS SubmitによるIPA再アップロードではない。

| 項目 | 確認結果 |
|---|---|
| App | `6801572125`／`com.kimoto.sengoku.gojoinbook` |
| Version／Build | **1.3.0 (29)**／VALID |
| Review Submission ID | `1f6a4bd3-a5d3-486d-927b-960246dac993` |
| Apple受付日時UTC | 2026-12-06T05:27:32.512Z |
| 再取得日時UTC | 2026-12-06T05:27:35.668Z |
| submission／appStoreVersion | ともにWAITING_FOR_REVIEW |
| 公開設定 | **MANUAL維持**。自動リリースへ変更なし |
| Build source | `24070abd20c05d33ccec62e4471c70fc4a763c03` |
| 実機受入記録 | `e32e42f819ae21f3dca0c8a0862c3f7a02faf16d`。アプリの非公開repo `sengoku-souroku/sengoku-goshuin-book` の `feature/v1.3-backup-restore-c` へpush・SHA確認後に提出 |

証拠：[`asc-review-submission-result.json`](asc-review-submission-result.json)。アプリ側の詳細記録は `docs/08_release/V1_3_BUILD29_APP_REVIEW_SUBMISSION.md`。

提出直前にBuild選択、最終原稿との概要・最新情報・審査メモ一致、画像20枚COMPLETE・ID／順序／MD5一致、審査連絡先保持、公開v1.2.0不変を照合した。対象v1.3.0だけを1項目としてsubmissionに追加し、submitted=trueを1回送信した。既存IAPの再提出や課金変更なし。Appleの提出validationでエラーなし。

提出後のGETで審査待ち・Build29 VALID・手動リリース・公開v1.2.0 (27)不変を確認した。審査承認・審査完了を示すものではない。今回の認証鍵やJWT、審査連絡先の実値はGitへ保存していない。

## 一般公開の停止条件

正式v1.2.0からRCへの実機更新保持と、その後のiPhone再起動保持は**UNVERIFIED**を維持する。最大文字サイズ3画面・VoiceOver5項目、既存Backup／Restore・R1/R2等のPASSも維持し、再試験していない。

**一般公開HOLDの解除には、上記更新保持2項目の実機PASS、またはユーザーによるこの未確認項目の明示的な延期承認が必要。** 審査提出の承認やAppleの審査承認を、延期承認・一般公開承認に読み替えない。承認されても勝手に手動リリースしない。

サイト公開mainは引き続き `a88f787`。サポート／Privacyの版別案内だけを公開し、v1.3公開後向けトップや販促画像を先行公開していない。

**新Build0、新OTA0、アプリ一般公開0、課金変更0、アプリコード変更0、既存PASS再試験0。提出と記録を完了したため、ここで停止する。**
