param(
  [string]$SourceFolder = (Join-Path $env:USERPROFILE 'Downloads/sengoku_goshuin_appstore_10_1206x2622')
)
$ErrorActionPreference = 'Stop'
$expectedBranch = 'prep/v1.3-site-20261205'
$files = @(
  '01_castle_collection.png',
  '02_register.png',
  '03_browse.png',
  '04_detail.png',
  '05_photos.png',
  '06_castle_map.png',
  '07_premium_books.png',
  '08_premium_pdf_layout.png',
  '09_premium_pdf_crop.png',
  '10_premium_pdf_preview.png'
)
$branch = (git branch --show-current).Trim()
if ($branch -ne $expectedBranch) { throw "Checkout $expectedBranch before importing originals. Current: $branch" }
$root = (git rev-parse --show-toplevel).Trim()
if (-not $root) { throw 'Git repository not found.' }
if (-not (Test-Path -LiteralPath $SourceFolder -PathType Container)) { throw "Source folder missing: $SourceFolder" }
$destination = Join-Path $root 'assets/appstore/v1.2-original'
New-Item -ItemType Directory -Force -Path $destination | Out-Null
foreach ($f in $files) {
  $source = Join-Path $SourceFolder $f
  if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Source file missing: $source" }
  Copy-Item -LiteralPath $source -Destination (Join-Path $destination $f) -Force
}
git add -- 'assets/appstore/v1.2-original'
git diff --cached --stat
$changes = (git diff --cached --name-only) -join "`n"
if ($changes) {
  git commit -m 'assets(appstore): preserve original ten v1.2 promo screenshots'
} else {
  Write-Host 'No screenshot changes to commit.'
}
Write-Host 'Completed locally; no push or production deployment was performed.'
