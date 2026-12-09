# Transcribing into cv.typ: what the writing guide does not cover

Read `docs/writing-cv.md` in the new repository first: every building block with an example,
and the characters Typst reads as markup. This file adds only what matters when the words
come from somebody's PDF.
`style.typ` is the source of truth for the blocks; if a document disagrees with it, the file
wins.

## Unusual originals

- **A scan with no text layer:** transcribe from the images and treat every number, date and
  name as unconfirmed.
- **A page that is neither A4 nor Letter** (one tall page from a web builder) cannot be
  matched: use the paper of the nearer width, expect a different page count, and say so in
  the hand-over.
- **Two columns:** put the wide column's sections first (that is where the jobs are) and the
  narrow column's after, each in its own order, and ask the owner whether that order is right.
  The person's own phone, email or link in the narrow column goes under the name (see
  "Contact line").
- **A grid of items** (skills in four columns) becomes lines. Take the order from the text
  layer when it is clear (`pdftotext -raw` gives the order the file itself was written in:
  down each column, or across each row); when it is not, read row by row. Either way, put
  both orders in a `// CONFIRM` so the owner can say which they meant.
- **A closing line of the page** (a consent clause, a declaration with place and date, a
  signature) stays last, wherever its column puts it in the reading order. Otherwise do not
  move a line to the bottom of the page because it reads like small print.
- **Graphics are not rebuilt.** List each in the pull request as not carried over, with the
  setting that can bring something like it back if the owner asks later: `level-style` (dots
  or a bar), `tag-style` (boxes), `chart-style` (a stacked bar; there is no pie or ring),
  `photo` (round). Say plainly where nothing can (a second column, dates in a left column).
  A change of look is a pull request of its own, after this one.
- **What belongs to the file, not the CV:** a caption added by whoever distributed the file
  ("Sample Resume", "Sample Resume (page 2)") and the original's own page footer (a date, a
  page number). Leave them out and list them under "Changed on purpose". A line that is part
  of the page's content, even an odd one (a disclaimer above the name, a quote under it),
  stays in the place the original has it, with a `// CONFIRM` asking whether to keep it.

## Printed labels and titles

A word the original prints is kept even when the template shows the same thing another way.

- A label before a value ("Phone:", "Date of birth:", "E-mail-ID:") stays in front of its
  value, also beside an icon.
- A heading over the contact details ("Contact", "Personal details") stays where it stood,
  as a `#section` or a bold line, over the lines that do not go to the contact line (a date
  of birth, a nationality, skills, an address standing with such lines). With nothing left
  under it, leave it out and list it under "Changed on purpose".
- A title the page gives itself ("RESUME", "Curriculum vitae") is the `kind:` of
  `cv.with(...)` when it is that word alone: it then prints in the page footer, not where
  it stood, which you name in the pull request ("CV", "Resume", "Lebenslauf", "Резюме",
  "קורות חיים"), and otherwise a line of its own where it stood. If the original uses none,
  write `kind: ""`: the footer then prints the name alone.

## Emphasis and the heading's joins

- If the original prints the role or the degree in bold or italics on its own line, write it
  as `*Role*` or `_Role_` on its own line under the heading. Do not fold it into the grey
  part of the heading: long titles wrap badly there.
- A heading's title is bold; a part the original prints in regular weight is written
  `#text(weight: "regular")[…]` inside it.
- The dash the template prints between title and organisation is not in most originals:
  where the original has a space or a new line there, set `entry-join` in `style.typ` to
  `"space"` or `"line"` so that no character is added.
- Where the original marks the links in its text (colour, underline), set `body-links` to match.

## Contact line

- The person's own phone, email or link (a profile, a website; not a referee's or an
  employer's, and not one inside an entry or a sentence) goes into the contact line under the name, wherever else the original prints
  it: in a side column, under a heading of its own, at the end of the page. Keep their
  order, after what already stands under the name, and name the move in the pull request.
  One the original prints under the name as well stays in both places. A place or an address
  moves with them only when it would otherwise be left alone where they stood: under their
  heading, or with no heading at all.
- Use the icons for phone, email, LinkedIn, GitHub, location and website where the original
  has that item; they stand in for a mark the original prints between the items (`|`, `·`).
  Link text can be the address as printed. If the name itself is a link in the original,
  keep that link.
- An item of a kind with no icon here (X, ORCID, GitLab, Mastodon, Telegram, a postal
  address) must not borrow another kind's icon. If its value already says what it is (a
  street address, a `t.me/…` or `x.com/…` link, an "orcid.org" address), write the value
  alone: the original printed no word there, and neither do you.
- Only when the bare value would be a riddle ("\@handle" that could be any service) and the
  PDF itself says which service (a link, an icon), add the service's name as a word, with a `// CONFIRM` above it, and list every such added word in
  the pull request under "Changed on purpose" as words added: the owner did not write them.
  Where the PDF does not say, type the value alone with a `// CONFIRM` asking which service.

## Fitting the pages

- If the page count grew (it cannot be compared when the original's page is neither A4 nor
  Letter), change the settings in this order and stop as soon as it fits: `margin-y` (down to
  13mm), then `body-size` (down to 9.5pt; 9pt only for a dense one-page original), then
  `section-space` (down to 12pt) and `entry-space` (down to 9pt). Comment each changed
  setting with the template's value.
- If nothing brings it back (a two-column original usually needs a second page in one
  column), go back to the roomiest settings that give a tidy last page, do not cut content,
  and say in the pull request how full the last page is.
- A bad page break (a page starting with the last line of a job, a heading ending a page):
  there is no setting for it. Move `margin-y` by a millimetre or two until the breaks fall
  between entries, note that the next edit can bring a bad break back, and report it in the
  hand-over as a limit of the template.
- A heading too long for its line wraps beside its date (a very long date goes on its own
  line under it). That is fine for a few long headings; if it happens on most of them,
  shorten nothing and tell the owner.

## Choosing the block for what the original shows

- A level shown as dots, stars or a bar, items in boxes, a pie or ring chart: `#level`,
  `#tags`, `#shares`. Count the marks, halves included; do not turn them into words
  such as "fluent". All three print as plain text until a setting draws them.
- `entry` prints **title** — organisation, with the dates at the right edge. Put whichever
  the original shows first as the title. If the original leads with the employer and puts the
  role on a second line, keep that order: the employer is the title, and the role a bold line
  under the heading. An optional plain line under the heading (what the company does) is
  written as a plain line.
- A bold line with details under it and no organisation or date (an achievement, a referee, a
  group of publications) is `#entry[Bold line][][]` followed by the details as plain lines,
  ending a line with ` \` where the original breaks it. Do not add `#v(...)` spacing by hand.
- Several short older jobs the original lists in one line each:
  `#row(sub: true)[*Employer:* what the original says][2017 – 2019]` under one `#entry`.
- `#tech[…]` is the tools line closing a job. If the original prints a label
  ("Technologies:"), keep it inside. After the last subentry it reads as the whole job's tools.
- `#subentry[#lead[Product] · Team][dates]`: `lead` is for grey words that only say where the
  team sits; keep the "·" outside it. A span bar (`bar:`) is drawn at once, so it is
  not part of an import: add one only if the person asks, in a later change.
- `#level(4, of: 5)` records a level the original shows as dots, stars or a bar; `#level(3.5, of: 5)`
  for a half. Use it inside a skill line: `#skill[Spanish][#level(4, of: 5)]`.
  In a right-to-left CV, a run of Latin names each with a level (`Python #level(4) , Go #level(2)`) goes inside
  `#keep-order[...]`: without it the last level prints at the far end of the line, beside the first name.
  After a word in running text, tie it to the word with `~` (`German~#level(3, of: 5)`): with a space
  it can drop to the next line and stand beside the next item. Several such pairs the original
  parts only by gaps: `Python~#level(5, of: 5) #h(1em) SQL~#level(4, of: 5)`.
- `#shares[Client work][12][Teaching][5][Writing][3]` records parts of a whole that the original
  draws as a pie, ring or stacked bar: labels and sizes alternate. `#shares(values: true)[...]` also prints the
  sizes; use it only when the original prints them, and type each as the original prints it
  (`[45%]`, `[12,5]`): a size is printed as typed. A size like `1.234` or `1,234` stops the build, since it could be a thousand or a decimal.
  Take the sizes from the chart; the PDF's text layer often has them even when the page does
  not print them. Add a `// CONFIRM` naming where they came from.
- A line or column chart over time, a map or a network is too much for these blocks: leave it
  out, say in the pull request what it showed, and keep any figures it printed as a list. Do
  not write Typst drawing code for it in `cv.typ`.
- `#tags[C++][SQL][Kafka]` records short separate items the original shows in boxes.
- A name ending in "++" can be cut at a line's end ("C+" / "+"): look for it on the page, and write `#box[C++]` there.
- The template's icons (`#icon-mail`, `#icon-pin` and the rest) also work in the body, for
  example before a referee's email, when the original has the same icon there.
- `#footnote-line[…]` is for a consent clause or other small print at the foot of the last page.
- Text between `#header` and the first `#section` with no heading over it (a statement,
  personal details other than the phone, email and links, which go to the contact line) is
  written there, as paragraphs or `#skill` lines. Do not invent a heading for it.
- *A line under the name* (a job title, a motto): `#header(headline: [Data Engineer])[Name][…]`.
- *Two levels of headings* ("Publications" with "Journal articles" under it): `#section`
  for the upper, `#subsection[Journal articles]` for the lower.
- *A numbered list* (publications, a list the original numbers): `+ item` lines, which
  print 1., 2., 3. If the original's labels are not plain numbers ("[J16]", "C3"), keep
  each label as the first words of a `- ` bullet instead.
- *A table*: one `#entry` or `#row` per table row, in the table's row order. The first
  column's cell is the title; put the other cells in the organisation part, or as
  "Label: value" lines under it when the table has more than three columns. Keep every
  cell; say in the hand-over that the grid lines are gone. The column headings are words
  of the CV too: write each cell as "Heading: cell" with the heading exactly as printed
  ("Passing Year: 2011"), or, when that would repeat a heading on every line of a long
  table, print the headings once on a line of their own above the rows. Never drop them.
- *An entry with four parts* (organisation, place, role, dates): the organisation and
  place share the heading, and the role goes on its own line under it (see "Emphasis and the heading's joins" above).
- *A code snippet or anything else with no block*: a plain paragraph, with a `// CONFIRM`
  saying what its form was. Report it as a gap in the hand-over.
- Link an employer or school only if the original did, or the person asks. A bare address
  the original does not link is written `#"https://…"`: Typst makes a bare address a link.
- Straight quote marks: Typst turns `"` and `'` into the curly quotes of the CV's language.
  That is usually what the original has, so compare; `\"` and `\'` keep them straight.
- A hyphen before a figure becomes a minus sign, and two or three hyphens a dash: where the
  original prints plain hyphens (a date like ": -20/09", a DOI, a code), type `\-20/09`,
  `-\-`, `-\-\-`. The word comparison does not tell a hyphen from a minus sign there.

## Non-Latin text

Set the CV's language in `style.typ`: `#let lang = "de"`. Do not set it in `cv.typ`.

The bundled font (Lato) covers Latin, Greek and Cyrillic. More are bundled for letters it
lacks, named in `script-fonts` in `style.typ`: Noto Sans Hebrew, Vazirmatn (Arabic, Persian, Urdu, Pashto, Kurdish; not Sindhi's own letters), Noto Sans Devanagari (Hindi,
Marathi, Nepali), and Noto Sans SC and TC (Chinese, Simplified and Traditional). The build ignores the computer's own fonts on purpose, so the page is the same
everywhere. A letter none of these has is **not** shown as a box:
Typst takes it, without any message, from one of its built-in fonts (Libertinus Serif, New
Computer Modern, a maths font). Three things can then happen:

- the script prints correctly but in another typeface than the Latin words beside it (Georgian,
  Armenian: a serif beside Lato);
- the script prints wrongly, because the font that happens to have the letters cannot shape
  them (this happened to Hindi before its font was bundled: conjuncts came out as separate
  letters with a visible stroke under them);
- no font has the letter, and a box or nothing is printed (Korean, Thai, Bengali).

`pdffonts build/cv.pdf` lists the fonts of a build: one that nobody asked for means letters
were taken from it. Always look at the page as well. The fix
is a font file for that script in `fonts/` (the owner adds it, or says which to add), with
its family name added to `script-fonts` in `style.typ`. Build and check again.

Chinese: set `lang` to say which form the text is in, because Simplified and Traditional
share their characters and only the font draws them differently: `"zh"` or `"zh-CN"` takes
Noto Sans SC, `"zh-TW"`, `"zh-HK"` or `"zh-Hant"` takes Noto Sans TC. No check sees the wrong
one: look at the original (简历 is Simplified, 履歷 Traditional) and at the page. The
Traditional font sets commas and full stops in the middle of their square, as is the custom
in Taiwan; an original made with a Simplified font has them low at the left, so say so in
the hand-over. Japanese needs Noto Sans JP added to `fonts/` and named first in
`script-fonts` (the Chinese fonts have the kana, but draw some kanji the Chinese way). The
word comparison takes such text character by character, since a line may end after any of
them. Lines are filled out to both edges (`justify`); a closing bracket or a single
character can still be left alone on a line: look at the page images, and change
`margin-x` by a millimetre or two rather than the words.

For Arabic the font decides whether the PDF's text can be read back at all. Vazirmatn gives
it back readable (not whole: see the end of this paragraph). Noto Sans Arabic, Noto Kufi Arabic and Noto Naskh Arabic do not: the page
looks right, but copied text (and what a job portal reads) has letters doubled and words in
pieces, and no font check shows it. After adding any Arabic font, run `pdftotext` on the
built PDF and read a few words. What is left with Vazirmatn: text tools give a letter with
a shadda or tanween twice ("جدًا" as "جدًاًا"), sometimes cut from its word, and so will a job
portal; and lam-alef with its two letters exchanged, in the original's text layer too. The
word comparison therefore compares Arabic words without their
marks and counts the marks by kind; a count that differs is a mark lost or added, or one the
original's text layer dropped: check it against the page images. Transcribe from the
images, not from the extracted text.

For Hindi the page prints right, but the PDF's text does not always read back as typed, and
changing the font does not help (tried with four Devanagari fonts on Typst 0.15.1). Typst
stores the right text beside each syllable; what a program gives back depends on whether it
uses that. `pdftotext` does, and still puts a space inside some words ("कंप्यूटर" as
"कं प्यूटर", 3 words of 7 in a test line); Apple's PDF reader does not, and gives wrong
letters. A job portal may do either. This is Typst's
[issue 4225](https://github.com/typst/typst/issues/4225), open as of December 2026. So for a
Hindi CV: a word the comparison reports as cut in two is checked against the page images
before it is called a difference, and the hand-over tells the owner that copied text and a
job portal's reading of the PDF may differ from the page.

## Right to left (Hebrew, Arabic)

With `lang` set to "he", "ar" and the like, the template turns the page: text starts at the
right, dates end the line at the left, and the name stands at the right
(`header-align = start`). What is left to you:

- **A contact line in Latin letters.** Each icon turns the direction, so a line of icons,
  English labels and values ("EMAIL: …  |  PHONE: …") comes out with its items in another
  order and labels parted from their values. Wrap the whole line: `#keep-order[…]`. Look at
  the built header beside the original's; no check sees this.
- **Punctuation beside an English word.** Word draws a full stop, colon or space on the
  wrong side of an English run inside right-to-left text. Type the reading order (the
  sentence as it would be read aloud), not the picture, and add one `// CONFIRM` for the page.
- **Figures in a range.** In right-to-left text "2019 – 2021" prints with 2021 on the left,
  or the other way round, depending on what stands next to it. Look at how the original
  prints each range, and wrap the ones that must keep their written order:
  `#keep-order[2019 – 2021]`. If the original itself is inconsistent, keep each as printed
  and add a `// CONFIRM`. A phone number always needs it: `#keep-order[+972 00 000 0000]`.
  Do not judge the order by eye alone: after building, `python3 "${CLAUDE_SKILL_DIR}/scripts/number_order.py" reference/original.pdf
  build/cv.pdf` measures it and lists each range that came out the other way round.
- **Latin words and signs inside a line** ("C++", ".NET", a bracket before an English word)
  can end up on the other side of their neighbour: "Python, C++" prints as "++Python, C".
  Wrap such a run: `#keep-order[Python, C++]`. Compare each such line with the original's
  image, not with its extracted text: text tools give right-to-left lines in several orders.
- **Abbreviations with a quote mark** (ע"מ, תמ"א): write the mark as `\"`, or as the proper
  gershayim character ״ if the original has it.
- The word comparison compares right-to-left words by their letters, so it passes a line whose
  word order came out differently; reading order is yours to check on the image.
