# v1.3.0登録情報の更新案（作成時点の履歴）

下記は当初の確認用文案です。2026-12-06に実装との照合・調整を行い、[最終原稿](V130_METADATA_FINAL.json)をv1.3.0のASCへ保存しました。[登録結果](ASC_V130_METADATA_RESULT_20261206.md)を参照してください。審査提出は行っていません。

## このバージョンの最新情報

・記録と写真のバックアップ・復元に対応しました。保存先を選んで手動で作成でき、大きなバックアップは自動で分割します。
・「ヘルプ・使い方」を追加しました。設定やバックアップ画面から操作方法と注意事項を確認できます。
・戻るボタンとお気に入りスイッチの見やすさを改善しました。
・画面から戻ったときの表示更新を見直し、スクロール位置の保持や写真のちらつきを改善しました。

※復元は現在の記録と写真をバックアップの内容で置き換えます。復元前に現在のデータをバックアップしてください。自動同期ではありません。

## 概要の追記案

■ バックアップ・復元
・記録、写真、御城印帳の情報をまとめて手動でバックアップできます。
・データ量に応じて、単一ファイルまたは複数ファイルを含むフォルダ形式を自動で選びます。分割されたフォルダは、内側のファイル一式をまとめて保管してください。
・iCloud Driveなどは利用者が選ぶ保存先です。アプリの自動クラウド同期機能ではありません。
・復元は現在のデータを全置換します。購入状態はバックアップに含まれません。
・バックアップは暗号化されません。保存先と共有範囲にご注意ください。空き容量や写真サイズ等の条件により作成・復元できない場合があります。

## 審査メモへ含める更新点

Version 1.3.0 (29) adds manual backup and restore, automatic multipart backups, contextual help, and navigation/UI improvements. No sign-in or test account is required.

Open Settings > Backup / Restore. Choose "バックアップを作成" to select a destination and create a backup. The app automatically selects a single file or a folder containing an index and parts according to the data size. Keep the entire folder together. The single-file sharing option remains available under additional operations.

Restore replaces all current records, books and photos only after validation. The app asks for explicit confirmation. It is not a merge or an automatic cloud-sync service. In-app purchase entitlements are excluded from backups. Backups are not encrypted. A photo exceeding 64 MiB causes the whole backup to be rejected; it is never silently omitted. Available storage and other validation limits apply.

The compatible production JavaScript update includes the contextual help and current button styling shown in the screenshots. With network access, launch the app and reopen it after the update has downloaded. A first/offline launch may show the embedded earlier button styling; the backup formats and safety behavior are unchanged. No account, additional purchase or data reset is needed for the update. Settings > Help provides usage guidance and backup warnings.

Retain the existing Premium Lifetime (non-consumable) product and sandbox purchase instructions. There is no new in-app purchase or subscription. Backup and restore are not purchase restoration. Existing user-created content stays on the device unless the user explicitly saves or shares a backup to a selected provider. The existing non-linked Device ID privacy declaration covers the Expo update installation identifier used for app functionality; no advertising/tracking feature is added.

提出前に、審査連絡先メールの正確な表記、最終的な日本語UI名、公式サポートページのv1.3対応時期をユーザーが確認してください。
