#!/bin/sh
# Build the CV on macOS or Linux. Needs Typst on PATH (https://typst.app, `brew install typst`).
# Only the fonts bundled in fonts/ are used, so every machine sets the page in the same fonts.
set -eu
CDPATH='' cd -- "$(dirname -- "$0")"
mkdir -p build
# The commit being built goes into the PDF's Subject field ("Source commit 0123456789ab").
# "-dirty" is added when files differ from that commit. Without Git, the field is left out;
# so it is when cv.typ is not in the repository (a folder lying inside another project's).
commit=""
if command -v git >/dev/null 2>&1 && git ls-files --error-unmatch cv.typ >/dev/null 2>&1; then
  commit=$(git rev-parse --short=12 HEAD 2>/dev/null || true)
  if [ -n "$commit" ] && [ -n "$(git status --porcelain -- . 2>/dev/null)" ]; then commit="$commit-dirty"; fi
fi
set -- --font-path fonts --ignore-system-fonts
if [ -n "$commit" ]; then set -- "$@" --input "commit=$commit"; fi
# Typst only warns about a font it does not have and sets the text in another one. For a CV
# that is a wrong page, so it stops the build here.
notes=$(mktemp)
status=0
typst compile "$@" cv.typ build/cv.pdf 2>"$notes" || status=$?
cat "$notes" >&2
if grep -q "unknown font family" "$notes"; then
  rm -f "$notes" build/cv.pdf
  echo "Not built: a font named in style.typ is not in fonts/ (see above). Check its spelling, or add its files to fonts/." >&2
  exit 1
fi
rm -f "$notes"
if [ "$status" -ne 0 ]; then
  rm -f build/cv.pdf  # not the PDF of an earlier build, which would pass for this one
  exit "$status"
fi
echo "Built build/cv.pdf"
