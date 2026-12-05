#!/bin/bash
# Build the review files for a pull request into preview/:
#   CV_PR<N>_<commit>.pdf            the CV as it will be after the merge
#   CV_PR<N>_<commit>_compare.html   single-file A/B comparison of the base branch against it
# The commit in the name keeps a fresh download from being mistaken for an older one.
# Usage: compare/pr-preview.sh BASE_COMMIT PR_NUMBER [HEAD_COMMIT]   (needs typst and cwebp)
set -euo pipefail
CDPATH='' cd -- "$(dirname -- "$0")/.."
base="$1"; pr="$2"; head="$(git rev-parse "${3:-HEAD}")"
name="CV_PR${pr}_${head:0:7}"
out=preview; img=compare/img
rm -rf "$out" "$img"; mkdir -p "$out" "$img"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

# Typst only warns about a font it does not have and sets the text in another one; build.sh
# refuses such a page, and so does this. Usage: strict <typst compile arguments>
strict() {
  local status=0
  typst compile "$@" 2>"$tmp/err" || status=$?
  if [ "$status" -eq 0 ] && grep -q "unknown font family" "$tmp/err"; then status=1; fi
  return "$status"
}

if ! strict --font-path fonts --ignore-system-fonts --format png --ppi 144 cv.typ "$img/head-p{p}.png"; then
  cat "$tmp/err" >&2
  echo "No preview: the CV does not build, or names a font that is not in fonts/ (see above)." >&2
  exit 1
fi

# Render the base branch from its own snapshot; if it has no CV yet, or its CV does not build
# (the pull request may be the one that mends it), compare the new one with itself.
mkdir -p "$tmp/src"
git archive "$base" | tar -x -C "$tmp/src"
# A base from before it had a fonts folder is rendered with this checkout's fonts folder and this computer's fonts too.
fonts="$tmp/src/fonts"; own=(--ignore-system-fonts); [ -d "$fonts" ] || { fonts=fonts; own=(); }
base_name="base branch"
if ! { [ -f "$tmp/src/cv.typ" ] && strict --root "$tmp/src" --font-path "$fonts" ${own[@]+"${own[@]}"} --format png --ppi 144 \
    "$tmp/src/cv.typ" "$img/base-p{p}.png"; }; then
  echo "The base commit has no CV that builds: the comparison shows the pull request on both sides." >&2
  rm -f "$img"/base-p*.png
  for f in "$img"/head-p*.png; do cp "$f" "${f/head-p/base-p}"; done
  base_name="base branch (does not build: this is the pull request again)"
fi

python3 ./compare/standalone.py base head --a-name "$base_name" --b-name "PR #$pr (${head:0:7})" --out "$out/${name}_compare.html"
# The same PDF the build makes. On GitHub the tree built here is the pull request merged into
# main, which is not the pull request's own commit: the Subject field then says so.
stamp="${head:0:12}"
[ "$(git rev-parse HEAD)" = "$(git rev-parse "$head" 2>/dev/null)" ] || stamp="${head:0:12} merged into ${base:0:12}"
[ -z "$(git status --porcelain -- . 2>/dev/null)" ] || stamp="$stamp-dirty"  # as build.sh marks a PDF of uncommitted changes
typst compile --font-path fonts --ignore-system-fonts --input "commit=$stamp" cv.typ "$out/${name}.pdf"

ls -l "$out"
