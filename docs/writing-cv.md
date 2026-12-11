# Writing `cv.typ`

`cv.typ` is Typst markup. You need very little of it: plain text, `- ` for a bullet, `*bold*`,
`_italic_`, and the blocks below. Everything after `//` on a line is a comment and is not
printed; use `// CONFIRM …` and `// TODO …` for open questions.

## Characters that change meaning

Typst reads some characters as markup. Some of them change what your CV says **without any
error**, so check the PDF, not the source. Put a backslash before a character you mean
literally. This table is the one list of them; `AGENTS.md` and the skills point here.

| You type | The PDF prints | Write instead |
|---|---|---|
| `$5 and $7` | 5 ∧7 (a formula) | `\$5 and \$7` |
| `~30% faster` | 30% faster (the "about" is gone) | `\~30% faster` |
| `C#`, `#1` | an error, or 1 (the `#` is gone) | `C\#`, `\#1` |
| `List<String>`, `<br>` | List, and nothing (a label) | `List\<String>`, `\<br>` |
| `a@example.com` | an error: Typst looks for a label | `a\@example.com` |
| `*` or `_` around words | bold or italic | `\*`, `\_` when you mean the character; inside a word (`snake_case`, `a*b*c`) they print as typed |
| `lint --fix`, `A---B`, `wait...` | lint –fix, A—B, wait… (an en dash, an em dash, an ellipsis) | `lint -\-fix`, `A-\-\-B`, `wait.\..` |
| `-5`, `: -20/09` (a hyphen before a figure) | −5, : −20/09 (a minus sign) | usually wanted for a number; `\-5`, `: \-20/09` keep the plain hyphen |
| `C:\Users`, `DOMAIN\alex` | C:Users, DOMAINalex (the backslash is gone) | `C:\\Users`, `DOMAIN\\alex` |
| `a // b` | a (the rest of the line is a comment) | `a \/\/ b` |
| `a /* b` | a, and nothing after it until a `*/` (or the end of the file): a comment, with no error | `a \/\* b` |
| `= Title`, `/ Term: text` at a line's start | a heading; a term with its description | `\= Title`, `\/ Term: text` |
| `` `code` `` | code in a typewriter face, the backticks gone | `` \`code\` `` |
| `#link("…")[site];`, `#level(4, of: 5);` | the semicolon is gone: after a `#` call it only ends the call | `#link("…")[site]\;` |
| `"quoted"`, `it's` | the quote marks and apostrophe of the CV's language | nothing to do; `\"` and `\'` keep them straight. The name prints as typed in both places it stands (`cv.with(name: …)` and `#header`): for a curly apostrophe type `’` in both; the build stops when a word of the first is not in the second, which may hold more |
| `*M*achine` (bold inside a word) | an error: unclosed delimiter | `#strong[M]achine` |
| `https://example.org` typed bare | the address as a link | `#"https://example.org"` for plain text |
| a paragraph starting with `-`, `+` or `1.` | a list item | escape the first character: `\- text` |

No escaping is needed for `%`, `&`, `/` in dates, `+` inside words (C++), parentheses, and
dashes or curly quotes typed as the real characters (–, —, “ ”). Inside a block's square
brackets, brackets in the text must be balanced or escaped (`\[`, `\]`).

## The start of the file

```typst
#import "style.typ": *
#show: cv.with(name: "Alex Example")          // paper: "us-letter", kind: "Resume"

#header(headline: [Data Engineer])[Alex Example][
  #icon-pin~City, Country \
  #icon-phone~+00 000 000 000 #h(10pt)
  #icon-mail~#link("mailto:alex@example.com")[alex\@example.com] #h(10pt)
  #icon-linkedin~#link("https://www.linkedin.com/in/example")[LinkedIn]
]
```

Icons: `#icon-pin`, `#icon-phone`, `#icon-mail`, `#icon-linkedin`, `#icon-github`,
`#icon-link`. `~` joins an icon to its text; `\` at a line's end starts a new line;
`#h(10pt)` is a gap. The `headline:` line is optional.

## Sections and jobs

```typst
#section[Experience]

#entry[Senior Engineer][Example Corp, City][2021 – present]
- One achievement per bullet, with a number you can defend.
- Another.
#tech[Python, PostgreSQL, AWS]

#entry[Engineer][Earlier Ltd, City][2016 – 2021]
- …
```

`#entry[Title][Organisation, Place][dates]` is one job or degree. Leave the middle part empty
for a title alone: `#entry[Open-source project][][2024]`. `#tech[…]` is the quiet line of
tools that closes a job.

### Two roles at one employer (a promotion)

Give the employer one entry with the whole period, and each role a `#subentry`:

```typst
#entry[Example Corp][City][2016 – present]
#subentry[Senior Engineer][2021 – present]
- …
#subentry[Engineer][2016 – 2021]
- …
```

### Teams inside one job

```typst
#entry[Senior Engineer][Example Corp, City][2016 – present]
#subentry[#lead[Payments] · Platform team][2021 – present]
#also[and earlier in the data group][2016 – 2018]
- …
```

`#lead[…]` greys the opening words; `#also[note][dates]`, written right after the
subentry line, adds an earlier stretch of it.

`#subentry(bar: ((0.6, 1),))[Platform team][2021 – present]` draws a short bar beside the
line showing when in the job the team was: each pair is (from, to) as parts of the whole
job, here its last 40%. Give the fractions only if the owner or the original gives the dates
they come from.

### Short older jobs

```typst
#entry[Earlier roles][][2008 – 2016]
#row(sub: true)[*Example Travel:* booking app for hotel staff][2012 – 2016]
#row(sub: true)[*Example Bank:* internal tools][2008 – 2012]
```

## One-line items, skills, lists

```typst
#section[Education]
#row[MSc Computer Science, Example University][2008]

#section[Skills]
#skill[Languages][Python, SQL, Go]
#skill[Spoken][English (native), German~#level(3, of: 5)]

#section[Publications]
#subsection[Journal articles]
+ A. Example, B. Sample. "A title." _Journal_, 2023.
+ …
```

- `#row[text][date]`: a dated line.
- `#skill[Label][values]`: a labelled line.
- `#subsection[Title]`: a smaller heading inside a section.
- `+ item` numbers a list (1., 2., 3.); `- item` is a bullet. For labels of your own
  ("[J13]"), write them as the first words of a `- ` bullet.
- `#level(4, of: 5)` prints "4/5" (dots or a bar with `level-style`; dots up to a scale of ten); `#tags[A][B][C]` prints
  "A, B, C" (boxes with `tag-style`); `#shares[Client work][12][Teaching][5]` prints the
  labels of a chart (with a stacked bar above them if `chart-style` is `"bar"`).
- `#footnote-line[References on request]` is a closing line at the foot of the last page.

## Dates

Dates stand at the right edge. Use one format throughout. A heading too long for its line wraps beside its date.

## Other languages

Set `lang` in `style.typ` (`"de"`, `"fr"`, `"he"`, `"hi"` …), never `#set text(lang: …)` in
`cv.typ`. It sets the quote marks, and for Hebrew or Arabic turns the whole page right to left.

In a right-to-left CV, numbers and Latin words can print in an unexpected order:
"2019 – 2021" may come out as "2021 – 2019", and "Python, C++" as "++Python, C". Wrap what
must keep its written order: `#keep-order[2019 – 2021]`, `#keep-order[+972 00 000 0000]`,
`#keep-order[Python, C++]`. Always check these lines in the PDF.

## The look

All of it is the block of settings at the top of `style.typ`; each has a comment. The ones
people change most:

| Setting | For |
|---|---|
| `accent` | The colour of the name and headings |
| `font`, `heading-font` | Lato is bundled; "Libertinus Serif" is built into Typst; any other needs its files in `fonts/` |
| `body-size`, `margin-x`, `margin-y`, `section-space`, `entry-space` | Fitting the page |
| `uppercase-headings`, `section-rule`, `header-align` | Heading style |
| `photo` | A picture beside the name, in a circle |
| `entry-join` | Between a job's title and its organisation: a dash, a space, or a new line |
| `body-links` | Links in the text: plain, coloured, or coloured and underlined |
| `justify` | Lines filled out to both edges |
| `page-numbers`, `footer-name` | The page footer |
| `name-check` | `false` when the name in `cv.with` and the name in `#header` differ on purpose |
