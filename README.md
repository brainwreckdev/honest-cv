# honest-cv

A CV kept as source, and rules that let an AI assistant work on it without making things up.
The words are one [Typst](https://typst.app) file, the layout another, and the PDF is built
from them. Every change the assistant makes reaches you as a pull request with the rebuilt
PDF and a before/after comparison, and you merge it. Without GitHub it is a branch, with the
diff and the rebuilt PDF.

You can start from the CV you have: the assistant transcribes your PDF word for word, and scripts
compare the result with the original (words, signs, link addresses, the order of numbers).

<p><img src="docs/example.png" alt="The example CV built from this template" width="48%"></p>

## What "honest" means here

Say you tell the assistant: "I worked on the billing service; it got a lot faster."

| A usual AI rewrite | What the rules here give |
|---|---|
| "Led development of the billing service, improving performance by 40%" | "Worked on the billing service", and a question to you: how much faster, measured how? No number is written until you give one |

The assistant may use only facts that are already in your CV or that you state, in your
words. What it could not confirm stays marked in the source until you answer it:

```typst
// "it was the booking app, not the website" (owner, 2030-01-15).
// CONFIRM the start year: 2017 comes from the old PDF, not from the owner.
#row(sub: true)[*Example Travel:* booking app for hotel staff; Kotlin][2017 – 2018]
```

The rules are in [AGENTS.md](AGENTS.md). They are instructions and checks, not a guarantee:

- Nothing here can tell whether a fact is true, only where it came from.
- The word comparison proves the same words are there, not that they sit under the right job.
- A `// CONFIRM` note does not stop you from sending the PDF. Search for `CONFIRM` and `TODO`
  before you do.

## Start from the CV you have (a PDF or a Word file)

You need a coding assistant ([Claude Code](https://claude.com/claude-code), Codex or
Antigravity), Git, [Typst](https://typst.app) 0.15.1 or newer (this repository's workflow
builds with 0.15.1), Python 3 and Poppler, and for a repository on GitHub its command-line
tool `gh`. The Python library
[pypdf](https://pypi.org/project/pypdf/) is optional (`python3 -m pip install pypdf`): with it
the links of the original PDF are listed more surely. The assistant checks for the tools before
it reads the PDF and says how to install whatever is missing.

1. Clone the template and start the assistant in its folder:
   `git clone https://github.com/brainwreckdev/honest-cv && cd honest-cv && claude`
   (or `codex`, or `agy`). Git for Windows without symbolic links checks out
   `.agents/skills` as a small text file, and Codex and Antigravity then do not find the
   skills: delete that file and copy `.claude/skills` to `.agents/skills` (in the new
   repository too).
2. Ask: "rebuild my CV from ~/Documents/my-cv.pdf". The file can be anywhere on the
   computer. A Word file: export it to PDF first.
3. The assistant tells you where the CV will go before it creates anything (a private GitHub
   repository, or a folder on this computer only) and makes a new repository in a folder of
   its own, not inside the template's clone.

A shortcut for Claude:

[![Open in the Claude desktop app](https://img.shields.io/badge/Open_in_Claude-Desktop_app-1a4480?style=for-the-badge)](https://brainwreck.dev/honest-cv/#desktop)
[![Open Claude Code in a terminal](https://img.shields.io/badge/Open_in_Claude-Terminal-1a4480?style=for-the-badge)](https://brainwreck.dev/honest-cv/#terminal)

The buttons lead to a page that opens Claude with a request typed in, for you to read and
send: it asks for your PDF and whether the repository goes to GitHub or stays on this
computer, then does what the steps above do. Claude itself needs a plan that includes
Claude Code.

What you get is a pull request (or, without GitHub, a branch) holding your CV transcribed
word for word, typos included, in the template's own look. It has been compared with the
original by script (words, signs, link addresses, the order of
numbers) and reread by other agents where the assistant can start them, and it comes with a
list of open questions. Nothing is
reworded at this step.

After you have merged that first pull request, ask "help me improve my CV" in the new
repository: the assistant reviews it, asks you for the facts that are missing, drafts wording
only from what you said, and delivers each accepted change as a small pull request.

Working with an assistant sends your CV to that assistant's provider.

## Start from the example, by hand

You need Git, and Typst 0.15.1 or newer (`brew install typst`, `winget install Typst.Typst`,
or a download from its releases page) to build.

```sh
git clone https://github.com/brainwreckdev/honest-cv my-cv && cd my-cv
./build.sh              # Windows: .\build.ps1     → build/cv.pdf
```

1. Read "Characters that change meaning" in [docs/writing-cv.md](docs/writing-cv.md) first:
   a typed `$` or `~` can change what the CV says with no error. The same page shows every
   building block with an example.
2. Edit `cv.typ`: replace the example's words with yours. The name stands twice at the top;
   the first goes into the page footer and the PDF's title. The build stops when a word of
   the first is not in the second (the second may hold more: a title, a second spelling).
3. Build again and look at the PDF.
4. Run `tools/start-your-cv.sh` (on Windows, in Git Bash) to make the repository yours. It lists what it will do and
   asks first: it deletes the template's Git history and the files that belong to the
   template only (its tests, its guide, this script), replaces this README with a short one,
   and makes one first commit. The `LICENSE` file moves to `tools/LICENSE-honest-cv`: it covers
   the template's code, not the words of your CV. Build once more, so the PDF records your own commit, then push to a
   **private** repository of your own.

The look is a block of settings at the top of `style.typ`, each with a comment: colours, font,
text size, margins, spacing. To fit a page, change `margin-y`, then `body-size`, then `section-space` and
`entry-space`.

## Privacy

- A CV holds your phone number, address and work history. Keep the repository private, and
  remember that Git keeps every past version: making it public later publishes all of them.
- The `cv-from-pdf` skill commits the original PDF to `reference/`.
- Your commits carry your Git name and email address. Use your host's no-reply address if
  the repository may ever be public. A merge made on GitHub's website is written with your
  account's primary address, whatever `git config` says: GitHub's email settings have
  "Keep my email addresses private" for that.
- A photo (`photo` in `style.typ`) is embedded in the PDF as the file is, with whatever data
  the camera wrote into it. Strip that first.
- Built PDFs are kept as workflow artifacts, readable by anyone with access to the repository.

## Limits

- One fixed set of building blocks, one column, and no export to Word.
- Hebrew, Arabic, Hindi and Chinese are supported; in Arabic and Hindi, text copied from the
  PDF can differ from the page, and in a right-to-left CV a copied number or date range
  carries invisible direction marks.
- The skills were made and mostly tested in Claude Code. Codex and Antigravity have each
  done one whole import and one round of improving, in a local repository.

The details, the files in this repository and what the GitHub workflow does are in
[docs/repository.md](docs/repository.md).

## Contributing

Faults and ideas go to GitHub issues, changes come as pull requests: see
[CONTRIBUTING.md](CONTRIBUTING.md). Never put a real CV in either.

## Licence

[MIT](LICENSE). The fonts in `fonts/` are under the SIL Open Font Licence (`fonts/OFL*.txt`).
The icons were made for this template with the help of AI tools and are under the same MIT
licence; the LinkedIn and GitHub marks belong to their owners.
