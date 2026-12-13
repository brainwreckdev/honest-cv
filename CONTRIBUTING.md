# Contributing

Thank you for looking. This is a small template kept by one person, and it is meant to stay
small.

## Reporting a fault or proposing something

Use [GitHub issues](https://github.com/brainwreckdev/honest-cv/issues).

- **Never attach or paste a real CV**, yours or anyone else's: an issue is public and stays
  in search engines. Reproduce the fault with the example (`cv.typ`, "Alex Example") or with
  a few invented lines, and paste those.
- Say what you typed or ran, what you expected, and what came out: the lines of `cv.typ`,
  the settings you changed in `style.typ`, the command and its output, a picture of the
  page for a layout fault.
- Give your versions: `typst --version`, the operating system, and for a fault in a skill
  the assistant you used and the template commit (the first pull request of an imported CV
  names it; in a clone of the template, `git rev-parse --short HEAD`).
- A fault in your own CV's wording is not one for this repository; a fault in what a skill
  did to it is (described without the CV's content).
- A security problem (a way to make a build or a skill read files, run code or send data):
  report it privately through "Report a vulnerability" on the repository's Security tab.

## Sending a change

Pull requests are welcome. For anything larger than a fix, open an issue first: a change
that adds a setting, a building block, a script, a dependency or a document may be declined
however well it is made.

1. Fork, and branch from `main`. One topic per pull request.
2. Run the checks: `make test` (needs Typst 0.15.1 or newer, Python 3 with the pypdf
   library, Poppler and a Git clone; several minutes). `python3 tests/test_template.py NAME` runs only the groups whose names hold NAME.
3. A fix comes with one check that fails without it. A removal takes its checks with it.
4. If the page changes, say so and attach before and after pictures of the example;
   `docs/example.png` is rebuilt only when the example's look changes on purpose.
5. Say in the description what you checked and what you did not (Windows, for example:
   `build.ps1` is not run by the workflow).

What a change is weighed against:

- **Size.** The whole of it is about 4,000 lines outside the tests and fonts. A fix should
  be a few lines in the style of the code around it; where a sentence in a document or a
  clearer error message does the job, that is preferred to code.
- **Who meets the fault.** Someone following the README by hand, or importing an ordinary
  CV of one or two pages. Rare inputs get a stated limit before they get a special case.
- **The skills and `AGENTS.md` are instructions to an assistant.** Keep them short, ordered
  and free of rules nobody can check. A new rule replaces or sharpens an old one.
- **Fonts and icons.** A font is added only with its licence file and a reason no bundled
  font covers; fonts are most of the repository's size.
- **No private data anywhere**: commits, test files, pictures, issue text. Tests use
  invented people.

The workflow builds the PDF for a pull request from a fork and keeps the preview as the
run's artifacts; a maintainer may have to approve the run first.

## Licence

By sending a change you agree that it is published under the repository's
[MIT licence](LICENSE). Fonts keep their own licences (`fonts/OFL*.txt`).
