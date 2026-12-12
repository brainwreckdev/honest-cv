#!/bin/sh
# Turn a fresh clone of the template into your own CV repository. Run it once, from the clone:
#
#   tools/start-your-cv.sh
#
# It lists what it will do and asks first (CV_START_YES=1 skips the question, for scripts).
# What it does: deletes the template's Git history and the files that belong to the template
# only, writes a short README of your own, moves LICENSE to tools/LICENSE-honest-cv, and makes one first commit on `main`. Your edits to
# cv.typ and style.typ are kept. It adds no remote and pushes nothing.
# On Windows, run it in Git Bash, which comes with Git.
set -eu
CDPATH='' cd -- "$(dirname -- "$0")/.."

# Git settings left in the environment by another tool would point the commands below at another repository.
unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE GIT_COMMON_DIR GIT_OBJECT_DIRECTORY

[ -f cv.typ ] && [ -f style.typ ] || { echo "Run this from a clone of the template: cv.typ and style.typ are not here." >&2; exit 1; }
if [ ! -d tests ] || [ ! -d .claude-plugin ]; then
  echo "This folder has no tests/ or .claude-plugin/: it looks like a CV already made from the template. Nothing was changed." >&2
  exit 1
fi
# The folder must be a clone of its own: inside somebody else's repository, the history
# named below would be that repository's.
if [ ! -d .git ] || [ "$(git rev-parse --show-cdup 2>/dev/null || echo no)" != "" ]; then
  echo "This folder is not a Git clone of its own (it has no .git folder: a copy, a linked worktree, or a folder inside another repository). Clone the template and run this there. Nothing was changed." >&2
  exit 1
fi
scripts="build.sh compare/pr-preview.sh compare/standalone.py tools/setup-github.sh"
for f in $scripts; do
  [ -f "$f" ] || { echo "$f is missing: this is not a whole copy of the template. Nothing was changed." >&2; exit 1; }
done
# The commit's name and address, read now: deleting .git below also deletes a name and address
# set for this clone alone, so they are written into the new repository again.
who=$(git -c user.useConfigOnly=true var GIT_AUTHOR_IDENT 2>/dev/null | sed 's/ [0-9]* [-+][0-9]*$//')
name=$(git config --local user.name || true)
mail=$(git config --local user.email || true)
if [ -z "$who" ]; then
  echo "Git has no name or address for your commits yet. Set them first (for this folder; add --global for every repository), then run this again:" >&2
  echo "  git config user.name \"Your Name\"" >&2
  echo "  git config user.email \"you@example.com\"   # your host's no-reply address, if the repository may ever be public" >&2
  echo "Nothing was changed." >&2
  exit 1
fi

commits=$(git rev-list --count HEAD 2>/dev/null || echo 0)
last=$(git log -1 --format=%s 2>/dev/null || echo "none")
echo "This will, in $(pwd):"
echo "  - delete this folder's Git history ($commits commit(s); the last one: $last), with its remotes and branches"
echo "  - delete tests/, docs/example.png, docs/repository.md, CONTRIBUTING.md, .claude-plugin/ and this script (they belong to the template)"
echo "  - replace README.md with a short one for your CV"
[ ! -f LICENSE ] || echo "  - move LICENSE to tools/LICENSE-honest-cv: it is the template's licence, not your CV's"
echo "  - start a new repository on the branch main and commit everything else as \"My CV\""
echo "The commit will carry this name and address: $who"
echo "A personal address stays in the history for good; use your host's no-reply address if the repository may ever be public."
if [ "${CV_START_YES:-}" != 1 ]; then
  printf 'Type yes to go on: '
  read -r answer || answer=
  [ "$answer" = yes ] || { echo "Nothing was changed."; exit 1; }
fi

rm -rf .git tests docs/example.png docs/repository.md CONTRIBUTING.md .claude-plugin
rm -f README.md  # the name itself, so that a link standing there is replaced and not written through
cat > README.md <<'README'
# CV

A CV kept as source, made from the honest-cv template.

- `./build.sh` (Windows: `.\build.ps1`) builds `build/cv.pdf`.
- `cv.typ` holds the words, `style.typ` the look. `docs/writing-cv.md` shows how to write them.
- `AGENTS.md` holds the rules for an AI assistant working on this CV.
README
# The licence stays with the template's code, in a place where it does not claim the CV:
# a host reads any top-level LICENSE, and LICENSE-something too, as the whole repository's.
if [ -f LICENSE ]; then
  mv -f LICENSE tools/LICENSE-honest-cv
  echo '- `tools/LICENSE-honest-cv` is the licence of the honest-cv template, which this repository was made from. It does not cover the words of this CV. Keep the file.' >> README.md
fi
rm -f tools/start-your-cv.sh
git init -q -b main 2>/dev/null || { git init -q && git symbolic-ref HEAD refs/heads/main; }
[ -z "$name" ] || git config user.name "$name"
[ -z "$mail" ] || git config user.email "$mail"
git add -A
# Git on Windows records no executable bit by itself.
# shellcheck disable=SC2086
git update-index --chmod=+x $scripts
if git commit -q -m "My CV"; then
  echo "Done: one commit on main. Build once more (./build.sh): the PDF then records this commit, not the template's."
  echo "Add a remote of your own (a private repository) when you want one."
else
  echo "The files are ready and staged, but the commit was not made (see Git's message above)." >&2
  echo "When that is settled, run: git commit -m \"My CV\"" >&2
  exit 1
fi
