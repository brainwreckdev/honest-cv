# What is in the repository, and its limits

The README gives the short version. This page has the details.

## Files

- `cv.typ`, `style.typ`: the CV and its layout. The example is for the fictional "Alex Example".
- `fonts/`: Lato, and for other scripts Noto Sans Hebrew, Noto Sans Devanagari, Noto Sans SC
  and TC (Chinese) and Vazirmatn (Arabic), bundled so every machine sets the page in the same fonts. The
  two Chinese fonts are 28 MB of the roughly 30 MB in `fonts/`; a CV that needs neither can
  delete them and take their names out of `script-fonts` in `style.typ`.
- `icons/classic/`: six contact-line icons.
- `build.sh`, `build.ps1`, `build.cmd`: the build. The commit goes into the PDF's Subject
  field, so a PDF you sent can be traced to its source. `make watch` rebuilds on every save,
  but only `./build.sh` records the commit: run it once more before you send the PDF.
- `compare/`: the before/after comparison in a pull request's preview.
- `AGENTS.md`, `.claude/skills/`: the assistant's rules and procedures. The two skills are
  plain Markdown with a few Python scripts; the scripts need Python 3 and Poppler (one
  package; it has `pdftotext`, `pdftohtml`, `pdftoppm`, `pdfinfo`, `pdffonts` and `pdfdetach`). `links.py` also uses the Python library pypdf where it is
  installed (`python3 -m pip install pypdf`), to read where each link lies on the page.
- `.agents/skills`: a link to `.claude/skills`, where Codex and Antigravity look for skills
  (see "Assistants" below).
- `.claude-plugin/`: lets Claude Code install the two skills from the template as a plugin.
  A CV made from the template has them in `.claude/skills/` already.
- `tools/start-your-cv.sh`: turns a fresh clone into your own repository (see the README).
- `tools/setup-github.sh`: optional GitHub settings (see below).
- `tests/`: the template's own checks (`make test`; needs Typst, Python 3 with pypdf, Poppler and a Git clone).
  `tests/test_template.py` checks the template and the skills' scripts.
  `tests/test_mutations.py` makes one small change at a time (a digit, a sign, a unit, a range
  turned round) in six languages; the import skill's checking must report each one.

## Pull requests on GitHub

`.github/workflows/build.yml` builds the PDF on every push to `main` and every pull request.
On a pull request from the repository itself it adds a comment with two files: the PDF as it
will be after the merge, and a single-file A/B comparison with `main`. A pull request from a
fork gets the same two files as the run's artifacts. The current PDF of `main` is the
artifact of the latest run on `main`.

`tools/setup-github.sh` applies the settings this way of working expects: squash merges only,
pull requests required, the build must pass. It lists its changes and asks first. It replaces
the branch's existing protection rules, and branch protection on a private repository needs a
paid GitHub plan. Nothing else needs it.

## Making the repository yours by hand

`tools/start-your-cv.sh` does this; the steps, if you would rather do them yourself:

1. Delete `.git`, `tests/`, `docs/example.png`, `docs/repository.md`, `CONTRIBUTING.md`,
   `tools/start-your-cv.sh` and `.claude-plugin/`.
2. Replace `README.md` with a line about your CV, and move `LICENSE` to `tools/LICENSE-honest-cv`:
   it covers the template's code, not the words of your CV.
3. `git init -b main`, then `git add -A`.
4. On Windows only: `git update-index --chmod=+x build.sh compare/pr-preview.sh compare/standalone.py tools/setup-github.sh`,
   or the scripts will not start on other computers.
5. `git commit -m "My CV"`, build once more (the PDF records the commit it was built from),
   and push to a **private** repository of your own.

## Assistants

All three read `AGENTS.md` and find the two skills by themselves when started in the
repository's folder (the template's clone, or a CV made from it; Codex looks for skills
only inside a Git repository):

| Assistant | Start it | Where it finds the skills |
|---|---|---|
| Claude Code | `claude` | `.claude/skills/` |
| Codex | `codex` | `.agents/skills/` |
| Antigravity | `agy`, or open the folder in the app | `.agents/skills/` |

Then ask in plain words ("rebuild my CV from ~/Documents/my-cv.pdf", "help me improve my CV").

- `.agents/skills` is a symbolic link. Git for Windows without symbolic links checks it out
  as a small text file: delete that file and copy `.claude/skills` to `.agents/skills` there.
- Only Claude Code sets `${CLAUDE_SKILL_DIR}`, which the skills' commands use; the import
  skill says what to put in its place.
- The import skill's recheck uses reviewer subagents where the assistant can start them, and
  says in the pull request when it could not.
- The skills were made and mostly tested in Claude Code. Codex and Antigravity have each
  done one whole import of a two-page resume and one round of `cv-improve` on it, in a
  local repository, reviewer subagents included; the GitHub steps were not run in them.
- In a clone of the template, Codex may list the skills as `honest-cv:cv-from-pdf`, from the
  plugin folder; they are the same files.

To have the skills in Claude Code outside any clone, install them as a plugin:
`/plugin marketplace add brainwreckdev/honest-cv`, then `/plugin install honest-cv@honest-cv`.

## Getting the template's later fixes into a CV

A CV made from the template is a repository of its own and receives nothing by itself. To
take a fix: copy the changed files from the template (`style.typ` below its settings block,
`build.*`, `compare/`, `tools/setup-github.sh`, the workflow, `AGENTS.md`, `.claude/skills/`,
`.agents/skills`), keep your own `cv.typ` and settings block, build, and look at the page. A
setting the template has added since must be added to your block too, or the build stops
and names it.

## Limits

- One fixed set of building blocks. A table or a drawing of your own builds, but the style
  settings do not reach it.
- No export to Word, and no web page. The PDF is the output.
- One column, with dates at the right edge.
- Hebrew, Arabic, Hindi and Chinese are supported with the bundled fonts (for Traditional
  Chinese set `lang` to `"zh-TW"`). Other scripts beyond Latin, Greek and Cyrillic need a font
  file added to `fonts/`.
- Text copied from the PDF can differ from the page in two cases, and a job portal reads the
  same text:
  - an Arabic letter with a shadda or tanween is doubled;
  - a Hindi word can be cut in two or come out with wrong letters, depending on the program
    reading it.

  The page itself prints right in both. The cause is in Typst:
  [issue 4225](https://github.com/typst/typst/issues/4225).
