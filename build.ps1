# Build the CV on Windows. Needs Typst on PATH (winget install --id Typst.Typst).
# Only the fonts bundled in fonts/ are used, so every machine sets the page in the same fonts.
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force build | Out-Null
# The commit being built goes into the PDF's Subject field ("Source commit 0123456789ab").
# "-dirty" is added when files differ from that commit. Without Git, the field is left out.
$commit = ''
if (Get-Command git -ErrorAction SilentlyContinue) {
  # Outside a repository git complains on stderr; that must not stop the build.
  $ErrorActionPreference = 'Continue'
  # Only when cv.typ is in the repository: a folder lying inside another project's is not.
  git ls-files --error-unmatch cv.typ 2>$null | Out-Null
  if ($LASTEXITCODE -eq 0) { $commit = (git rev-parse --short=12 HEAD 2>$null) }
  if ($LASTEXITCODE -ne 0) { $commit = '' }
  if ($commit -and (git status --porcelain -- . 2>$null)) { $commit = "$commit-dirty" }
  $ErrorActionPreference = 'Stop'
}
$extra = @()
if ($commit) { $extra = @('--input', "commit=$commit") }
# Typst only warns about a font it does not have and sets the text in another one. For a CV
# that is a wrong page, so it stops the build here. Its messages are kept in a file to read.
$notes = [System.IO.Path]::GetTempFileName()
$ErrorActionPreference = 'Continue'
typst compile --font-path fonts --ignore-system-fonts @extra cv.typ build/cv.pdf 2>$notes
$status = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
$said = Get-Content -Raw -ErrorAction SilentlyContinue $notes
Remove-Item -Force -ErrorAction SilentlyContinue $notes
if ($said) { [Console]::Error.WriteLine($said) }
if ($said -match 'unknown font family') {
  Remove-Item -Force -ErrorAction SilentlyContinue build/cv.pdf
  [Console]::Error.WriteLine('Not built: a font named in style.typ is not in fonts/ (see above). Check its spelling, or add its files to fonts/.')
  exit 1
}
if ($status -ne 0) {
  Remove-Item -Force -ErrorAction SilentlyContinue build/cv.pdf  # not the PDF of an earlier build
  exit $status
}
Write-Host "Built build/cv.pdf"
