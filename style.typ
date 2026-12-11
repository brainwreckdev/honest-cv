// Shared CV style: page setup and the building blocks used by cv.typ.
// This is the place to make the CV your own. Keep the content in cv.typ.
//
// Layout: the text runs the full width and dates sit at the right edge (a right-to-left CV mirrors every side named here).

// ---------- design tokens: change these first ----------
#let ink = rgb("#1a1a1a") // body text, job titles
#let accent = rgb("#24384f") // the name and section headings; set it to `ink` for no accent
#let muted = rgb("#5a5a5a") // dates, locations, icons, footer
#let faint = rgb("#767676") // team dates inside a job, so the job's own dates stand out
#let lead-colour = rgb("#6e6e6e") // the grey opening words of a line inside a job: a team's product, an earlier employer
#let bar-fill = rgb("#8a8a8a") // filled part of a span bar
#let bar-track = rgb("#e6e6e6") // the rest of a span bar
#let rule-colour = rgb("#b8b8b8") // thin lines under section headings
#let link-colour = rgb("#1a4480") // links in the contact line, and in the body where `body-links` says so
#let body-links = "plain" // links outside the contact line: "plain" (the colour of the text they stand in), "colour" (link-colour) or "underline" (link-colour, underlined)
#let font = "Lato" // bundled in fonts/; to change it, add the font files there
#let heading-font = font // the name and section headings; "Libertinus Serif" is built into Typst
#let script-fonts = ("Noto Sans Hebrew", "Vazirmatn", "Noto Sans Devanagari", "Noto Sans SC", "Noto Sans TC") // bundled too; used only for letters the fonts above lack (Hebrew, Arabic, Hindi, Chinese)
#let body-size = 10pt // the size of the text; 6pt or more
#let name-size = 25pt // the name at the top
#let header-align = start // the name and contact lines: start (left, or right in a right-to-left CV), end, center, left or right
#let uppercase-headings = false // true gives "EXPERIENCE" in small spaced capitals
#let section-rule = "under" // the line with a section heading: "under", "over" or "none"
#let margin-x = 16mm // left and right page margins
#let margin-y = 18mm // top and bottom page margins
#let section-space = 20pt // space above a section heading
#let entry-space = 15pt // space above a job or degree
#let entry-join = "dash" // between a job's title and its organisation: "dash" (Title — Organisation), "space" (Title Organisation) or "line" (the organisation on a line of its own)
#let justify = auto // lines filled out to both edges: true, false, or auto (only in Chinese and Japanese, where that is the custom)
#let level-style = "text" // how #level(4, of: 5) prints: "text" (4/5), "dots" or "bar", each with the figure beside it
#let tag-style = "plain" // how #tags[A][B] prints: "plain" (A, B) or "chips" (outlined boxes)
#let chart-style = "list" // how #shares[A][8][B][2] prints: "list" or "bar", each with every label as text
#let photo = none // a picture beside the name: a file next to this one, such as "photo.jpg"; none for no picture
#let page-numbers = true // "1 / 2" at the bottom right of each page
#let footer-name = true // "Your Name — CV" at the bottom left of each page
#let name-check = true // the build stops when a word of cv.with(name: …) is not in #header; false when the two differ on purpose
#let lang = "en" // the language the CV is written in, as a two-letter code: "de", "fr", "pl", "uk", "he", "hi" … It sets the document's language, the quote marks typed as " and ', and the direction: Hebrew, Arabic and the like run right to left. Chinese alone may say which: "zh-CN" or "zh-Hans" (Simplified, also plain "zh"), "zh-TW", "zh-HK" or "zh-Hant" (Traditional).

// A mistyped value above stops the build here; it would otherwise give the default look in silence.
#let one-of(name, value, ..allowed) = assert(allowed.pos().contains(value), message: "style.typ: " + name + " is " + repr(value) + "; it can be " + allowed.pos().map(repr).join(", ", last: " or "))
#one-of("section-rule", section-rule, "under", "over", "none")
#one-of("level-style", level-style, "text", "dots", "bar")
#one-of("tag-style", tag-style, "plain", "chips")
#one-of("chart-style", chart-style, "list", "bar")
#one-of("header-align", header-align, start, center, left, right, end)
#for (k, v) in (("margin-x", margin-x), ("margin-y", margin-y), ("section-space", section-space), ("entry-space", entry-space), ("body-size", body-size), ("name-size", name-size)) {
  assert(type(v) == length and v.em == 0, message: "style.typ: " + k + " is " + repr(v) + "; write it as a plain length in mm or pt (16mm, 20pt), not in em or %")
}
#assert(body-size >= 6pt and name-size >= 6pt, message: "style.typ: body-size and name-size must be 6pt or more")
#assert(margin-x >= 0mm and margin-y >= 0mm, message: "style.typ: margins cannot be negative")
#assert(margin-y >= 8mm or not (page-numbers or footer-name), message: "style.typ: margin-y must be 8mm or more while the page has a footer (page-numbers, footer-name); below that the footer is cut off")
#assert(section-space >= 6pt and entry-space >= 6pt, message: "style.typ: section-space and entry-space must be 6pt or more; below that, lines print over each other")
#assert(2 * margin-x + 60mm <= 210mm and 2 * margin-y + 60mm <= 279mm, message: "style.typ: the margins must leave 60mm of the page for the text")
// This list decides the direction of the text (`dir` in cv).
#assert(lang.match(regex("^[a-z]{2,3}$|^zh-(CN|SG|TW|HK|MO|Hans|Hant)$")) != none, message: "style.typ: lang is \"" + lang + "\"; write the language's code alone, two or three small letters" + (if lower(lang.split(regex("[-_]")).at(0)).match(regex("^[a-z]{2,3}$")) != none { " (\"" + lower(lang.split(regex("[-_]")).at(0)) + "\")" } else { "" }) + ", without a country (only Chinese takes one: \"zh-TW\", \"zh-Hant\")" + (if lower(lang).starts-with("zh") { ". Chinese alone may say which, with a hyphen: \"zh-TW\" or \"zh-Hant\" (Traditional), \"zh-CN\" or \"zh-Hans\"." } else { "" }))
#one-of("body-links", body-links, "plain", "colour", "underline")
#one-of("entry-join", entry-join, "dash", "space", "line")
#one-of("justify", justify, auto, true, false)
#let lang-code = lang.split("-").first() // "zh" of "zh-TW"
#let lang-region = if not lang.contains("-") { none } else { (Hans: "CN", Hant: "TW").at(lang.split("-").last(), default: lang.split("-").last()) }
#let traditional = lang-region in ("TW", "HK", "MO") // Chinese in its Traditional forms: the same characters, drawn differently
// (Both the two-letter and the three-letter codes: "heb" must not come out left to right.)
#let right-to-left = lang in ("he", "yi", "ar", "fa", "ur", "ps", "sd", "ug", "dv", "ckb", "ks", "heb", "yid", "ara", "fas", "per", "urd", "pus", "snd", "uig", "div", "kas", "iw", "ji", "prs", "pnb", "skr", "lad", "bgn", "nqo", "syr", "arc", "sam", "sdh", "lrc", "mzn", "glk", "bal", "khw", "brh", "azb", "luz", "bqi", "hno", "arz", "apc", "ary", "acm", "ajp", "aeb", "arq")
// The plain words of a piece of content.
#let words-of(c) = if type(c) == str { c } else if c.func() == metadata { if type(c.value) == dictionary { c.value.at("cv-words", default: "").trim() } else { "" } } else if c.func() == smartquote { if c.double { "\"" } else { "'" } } else if c.has("text") { c.text } else if c.has("children") {
  c.children.map(words-of).join("", default: "")
} else if c.has("body") { words-of(c.body) } else if c.has("child") { words-of(c.child) } else if c.func() == [ ].func() { " " } else { "" }

// The text of cv.typ as typed, in the order typed: `compare_text.py --source` compares the
// original's characters with it, since text read back from the built PDF comes in the order
// of the page, with a page footer, and with some marks doubled. Bullets are not in it; a
// numbered item's figure is. What is laid out inside a `layout` or `context` of cv.typ's own is
// not seen (the blocks of this file that do so say their words with `said`): such text shows in
// the comparison as missing, never as present.
#let source-text(c) = if c == none { "" } else if type(c) == str { c } else if type(c) != content { "" } else if c.has("label") and c.label == <cv-drawn> { " " } else if c.func() == metadata {
  if type(c.value) == dictionary and "cv-words" in c.value { c.value.at("cv-words") } else { "" }
} else if c.func() == smartquote { if c.double { "\"" } else { "'" } } else if c.func() in (linebreak, parbreak) { "\n" } else if c.has("text") {
  if type(c.text) == str { c.text } else { source-text(c.text) }
} else if c.has("children") {
  let out = ""
  let n = 0
  for k in c.children {
    if k.func() == enum.item { n = if k.has("number") and k.number != auto and k.number != none { k.number } else { n + 1 }; out += str(n) + ". " + source-text(k.body) + "\n" } else {
      if k.func() not in ([ ].func(), parbreak) { n = 0 }
      out += source-text(k)
    }
  }
  out
} else if c.func() == enum.item { "1. " + source-text(c.body) + "\n" } else if c.func() == list.item { source-text(c.body) + "\n" } else if c.has("body") { source-text(c.body) } else if c.has("child") { source-text(c.child) } else if c.func() in ([ ].func(), h, v) { " " } else {
  // A formula's parts ("10^6": a base and what is raised): every piece of content the element holds, in its order.
  c.fields().values().filter(x => type(x) == content).map(source-text).join("")
}
// What the template draws between two typed pieces (the dash of "Title — Organisation", the
// comma between tags): on the page, but not typed in cv.typ, so not part of its recorded text.
#let drawn(c) = [#box(c)<cv-drawn>]
#let said(..parts) = metadata((cv-words: parts.pos().map(source-text).join(" ") + "\n"))

// Keeps figures in their written order inside right-to-left text, where "2019 – 2021" would
// otherwise print as "2021 – 2019":  #keep-order[2019 – 2021]
// (In a left-to-right CV it adds nothing: the marks would only sit in the PDF's text.)
// Arabic-Indic figures ("٢٠٢٠ – ٢٠٢٤") still run right to left inside those marks, so a run of
// them with no right-to-left letters is also told to run left to right as a whole.
#let in-keep-order = state("cv-in-keep-order", 0)  // how many #keep-order the text is inside: one can hold another, and the footer has its own
#let keep-order(body) = if not right-to-left { body } else {
  let body = { in-keep-order.update(n => n + 1); show "\u{200F}": none; body; in-keep-order.update(n => n - 1) }  // an icon's own right-to-left mark would turn the figures beside it round in here
  let w = words-of(body)
  let kept = if w.contains(regex("[\u{0660}-\u{0669}\u{06f0}-\u{06f9}]")) and not w.contains(regex("[\u{0590}-\u{065f}\u{066e}-\u{06ef}\u{06fa}-\u{08ff}\u{fb1d}-\u{fefc}]")) [\u{2066}\u{202d}#body\u{202c}\u{2069}] else [\u{2066}#body\u{2069}]
  // A short piece (a range, an amount) stays on one line: broken over two, its ends stand at
  // opposite edges of the page, hard to read and beyond what number_order.py can compare.
  if w.clusters().len() <= 30 and not w.contains("\n") [\u{2066}#box(kept)\u{2069}] else { kept }
}

// Puts `label` (a date) at the end of the line with `content`. When the line is too long for both, the heading wraps beside
// the date, which stays on the first line at the same edge as every other date; only where
// that would leave the heading under 70mm (a very long date) does
// the date go on its own line under the heading.
#let dated(label, content, ..args) = said(content, label) + {
  let date = text(fill: muted, size: 0.92em, ..args, label)
  layout(size => {
    let wide = measure(date).width
    if measure(content).width + wide + 10pt <= size.width {
      content
      h(1fr)
      box(inset: if right-to-left { (right: 8pt) } else { (left: 8pt) }, date)
    } else if label == [] or label == none {
      content
    } else if size.width - wide - 8pt >= 70mm {
      // The zero-width space gives the date's line the heading's height, so the two share a baseline.
      grid(columns: (1fr, auto), column-gutter: 8pt, content, align(end)[\u{200B}#date])
    } else { content; linebreak(); date }
  })
}

// ---------- page setup ----------
// Use at the top of cv.typ:  #show: cv.with(name: "Your Name")
// paper: "a4" or "us-letter". kind: the word used in the document title and the page footer:
// "CV", "Resume", or the CV's own word in its language ("Lebenslauf", "Резюме"); "" for none.
// The font asked for, then the bundled fonts for other scripts.
// Simplified and Traditional Chinese share their characters; the first font that has one draws it.
// So for Traditional the Simplified font goes to the end of the list.
#let fonts-for(f) = (if type(f) == array { f } else { (f,) }) + {
  let s = if type(script-fonts) == array { script-fonts } else { (script-fonts,) }
  if traditional { s.filter(x => x != "Noto Sans SC") + s.filter(x => x == "Noto Sans SC") } else { s }
}
#let cv(name: "Your Name", paper: "a4", kind: "CV", body) = {
  // The limits on margins are worked out for these two widths.
  assert(paper in ("a4", "us-letter"), message: "cv: paper is \"a4\" or \"us-letter\", not " + repr(paper))
  // The build scripts pass the Git commit (--input commit=...); it goes into the PDF's
  // Subject field, so a PDF you sent can be traced to its source. No flag, no Subject.
  let commit = sys.inputs.at("commit", default: none)
  set document(
    title: if kind == "" { name } else { name + " — " + kind },
    author: name,
    description: if commit != none { "Source commit " + commit } else { none },
  )
  set page(
    paper: paper,
    margin: if right-to-left { (right: margin-x, left: margin-x + 1mm, top: margin-y, bottom: margin-y) } else { (left: margin-x, right: margin-x + 1mm, top: margin-y, bottom: margin-y) },
    footer: context text(size: 8.5pt, fill: muted)[
      #if footer-name [#name#if kind != "" [ — #kind]]
      #h(1fr)
      #if page-numbers { keep-order[#counter(page).display() / #counter(page).final().first()] }
    ],
  )
  set text(font: fonts-for(font), size: body-size, fill: ink, lang: lang-code, region: lang-region, dir: if right-to-left { rtl } else { ltr }, hyphenate: false, number-width: "tabular")
  set par(justify: if justify == auto { lang-code in ("zh", "ja") } else { justify }, leading: 0.68em, spacing: 0.68em)
  // A link in the body: marked only where body-links says so. The contact line colours its own.
  // A set rule, so a place with its own colour for links (the name, a short older job's grey words) keeps it.
  show link: set text(fill: link-colour) if body-links != "plain"
  show link: it => if body-links != "underline" { it } else { context if state("cv-in-header", false).get() { it } else { underline(offset: 1.5pt, stroke: 0.5pt, it) } }
  set list(marker: text(fill: muted)[•], indent: 0pt, body-indent: 7pt, spacing: 0.74em)
  [#metadata(source-text(body))<cv-source>]
  state("cv-name", none).update(name)  // #header checks its own name against this one
  body
}

// ---------- building blocks ----------
// Name with the contact lines underneath, across the full width. A line the original prints
// under the name (a job title, a motto) goes in `headline`:
//   #header(headline: [Data Engineer])[Alex Example][contact lines]
#let in-header = state("cv-in-header", false)
// The name is typed twice: in cv.with(name: …) for the page footer and the PDF's title, and in
// #header for the top of the page. Every word of the first must stand in the second, in its
// order and with the same marks; capitals aside. #header may hold more (a title, a second
// spelling in brackets, letters after the name).
#let name-clean(s) = s.normalize(form: "nfc").replace(regex("[\u{ad}\u{61c}\u{200b}\u{200e}\u{200f}\u{202a}-\u{202d}\u{2060}\u{2066}-\u{2069}\u{feff}]"), "")  // without the marks of #keep-order, which do not print
#let name-words(s) = name-clean(s).split(regex("[\\s,;:()\\[\\]/|\u{3001}\u{3008}-\u{3011}\u{3014}\u{3015}\u{ff0c}\u{ff1b}\u{ff1a}\u{ff08}\u{ff09}\u{ff0f}\u{ff3b}\u{ff3d}\u{ff5c}\u{ff62}\u{ff63}\u{060c}\u{061b}]+")).filter(w => w != "")
// A word of #header all in capitals is compared without accents, which capitals may drop or
// change: ΝΙΚΟΣ for Νίκος, STRAUSS for Strauß, DENİZ for Deniz. Any other word, letter for letter.
#let name-bare(w) = lower(w).normalize(form: "nfd").replace(regex("\\p{M}"), "").replace("ß", "ss").replace("ı", "i").replace("ς", "σ")
#let name-match(top, w) = lower(top) == lower(w) or (top == upper(top) and top != lower(top) and name-bare(top) == name-bare(w))
#let same-name(short, top) = {
  let rest = name-words(top)
  let q(x) = "\"" + x + "\""
  for w in name-words(short) {
    let i = rest.position(x => name-match(x, w))
    if i == none {
      let plain(x) = lower(x).replace(regex("[\u{2018}\u{2019}\u{02bb}\u{02bc}\u{2032}\u{ff07}\u{05f3}`\u{00b4}]"), "'").replace(regex("[\u{2010}-\u{2015}\u{2212}\u{05be}]"), "-")
      let near = name-words(top).find(x => plain(x) == plain(w) and lower(x) != lower(w))
      return "cv.typ: the name is typed in two ways. cv.with(name: …) has " + q(short) + " (" + (if footer-name { "the page footer and " } else { "" }) + "the PDF's title); #header has " + q(name-clean(top).trim().replace(regex("\\s+"), " ")) + " (the top of the page). " + if near != none { "The apostrophe or hyphen of " + q(w) + " is another character in #header: copy the name from one place to the other. If they differ on purpose, set name-check to false in style.typ." } else { q(w) + " is not a word of #header, or not in that order. Type the name the same in both; #header may hold more words. If they differ on purpose, set name-check to false in style.typ." }
    }
    rest = rest.slice(i + 1)
  }
  none
}
#let header(name, contact, headline: none) = {
  set par(spacing: 0.68em, justify: false)  // justify is for the text's paragraphs, not for the name and the lines under it
  in-header.update(true)  // body-links leaves the name and the contact line as they are
  context { let n = state("cv-name", none).get(); let w = source-text(name); let m = if not name-check or n == none or type(w) != str or name-words(w).len() == 0 { none } else { same-name(n, w) }; assert(m == none, message: if m == none { "" } else { m }) }
  let words = align(header-align, {
    {
      show link: set text(fill: accent) // a name that is a link keeps the name's colour
      // The name prints as typed, with no smart quotes: the footer and the PDF's title are made from a plain string, and must say the same.
      text(font: fonts-for(heading-font), size: name-size, weight: "bold", fill: accent, { set smartquote(enabled: false); name })
    }
    let dots-below = words-of(name).contains(regex("[\u{0591}-\u{05c7}\u{0600}-\u{08ff}\u{0900}-\u{0dff}]"))  // Arabic letters carry dots under the line, the scripts of India vowel signs, Hebrew with its points too: nothing is pulled up under such a name
    if headline != none { v(if dots-below { 0pt } else { -0.28 * name-size }); text(size: 1.15em, fill: muted, { show link: set text(fill: muted); headline }) }  // 7pt under a 25pt name; less under a smaller one
    // The name's own line is tall; a headline's is not. Arabic letters carry dots under the
    // line that would touch the contact line, so a name in them is not pulled up.
    v(if headline != none { -1pt } else if dots-below { 0pt } else { -0.2 * name-size })  // 5pt under a 25pt name
    {
      show link: set text(fill: link-colour)
      text(size: 0.95em, fill: muted, contact)
    }
  })
  if photo == none { words } else {
    let picture = box(width: 24mm, height: 24mm, clip: true, radius: 50%,
      image(photo, width: 24mm, height: 24mm, fit: "cover"))
    grid(columns: (1fr, auto), column-gutter: 6mm, align: horizon, words, picture)
  }
  v(2pt)
  in-header.update(false)
}

// Section heading with a thin rule, across the full width.
#let section(title) = {
  assert(words-of(title).trim() != "", message: "#section needs a title, for example #section[Experience]")
  // Letters that join along a top line or to each other (the scripts of India, Arabic, Syriac, Mongolian) must not be spaced out,
  // and their marks below the line need the rule a little lower.
  let joined = words-of(title).contains(regex("[\u{0600}-\u{08ff}\u{0900}-\u{0dff}\u{1800}-\u{18af}\u{fb50}-\u{fdff}\u{fe70}-\u{feff}]"))
  // The rule sits 5pt up under a 10pt text; under a smaller one, less, or it would cut the letters.
  let pointed = words-of(title).contains(regex("[\u{0591}-\u{05c7}]"))  // Hebrew with its points, which hang under the line too
  let pull = 5pt * calc.min(1, body-size / 10pt) - (if joined or pointed { 2pt } else { 0pt })
  block(above: section-space, below: calc.max(section-space / 2, 5pt), sticky: true, {
  set par(spacing: 0.68em, justify: false)  // justify is for the text's paragraphs, not for a heading and its rule
  if section-rule == "over" { line(length: 100%, stroke: 0.5pt + rule-colour); v(-(4pt * calc.min(1, body-size / 10pt) - (if joined { 2pt } else { 0pt }))) }
  text(font: fonts-for(heading-font), weight: "bold", fill: accent, size: if uppercase-headings { 0.9em } else { 1.2em },
    // Wider spacing than 0.05em makes text extraction split serif capitals ("P UBLICATIONS").
    tracking: if not uppercase-headings or joined { 0pt } else if heading-font == "Lato" { 0.09em } else { 0.05em },
    if uppercase-headings { upper(title) } else { title })
  if section-rule == "under" { v(-pull); line(length: 100%, stroke: 0.5pt + rule-colour) }
})
}

// A heading inside a section, where the original has two levels ("Publications", and under it
// "Journal articles", "Conference papers"):  #subsection[Journal articles]
#let subsection(title) = block(above: entry-space, below: calc.max(4pt, calc.min(8pt, entry-space / 2)), sticky: true,
  { set par(justify: false); text(font: fonts-for(heading-font), weight: "bold", fill: accent, size: 1.05em, title) })

// One heading line per role or degree: bold title, organisation, dates.
// An empty organisation (#entry[Project][][2024]) prints the title alone, with no dash.
#let entry(title, org, dates) = block(above: entry-space, below: calc.max(4pt, calc.min(7pt, entry-space / 2)), sticky: true)[
  #set par(justify: false)  // a heading's line is not filled out
  #let has-org = org != [] and org != [ ]
  #let below = entry-join == "line" and has-org and title != [] and title != [ ]  // the organisation under the title; the dates stay on the title's line
  #dated(dates)[#if title != [] and title != [ ] [#text(weight: "bold", title)#if has-org and not below { if entry-join == "space" [ #text(fill: muted, org)] else [ #text(fill: muted)[ #drawn[—] #org]] }] else [#text(fill: muted, org)]]
  #if below { block(above: 0.68em, below: 0pt, text(fill: muted, org)) }
]

// Span bar: a short track standing for the whole job, with the time spent on one team filled in.
// segs: pairs of (from, to) as fractions of the job's length, oldest at the line's start (the right, in a right-to-left CV).
#let span-bar(segs, width: 38mm, height: 3.6pt) = box(width: width, height: height, baseline: -0.22em, {
  let side = if right-to-left { right } else { left }
  let way = if right-to-left { -1 } else { 1 }
  place(horizon + side, rect(width: width, height: height, radius: height / 2, fill: bar-track))
  for (a, b) in segs {
    assert(0 <= a and a <= b and b <= 1, message: "bar: each span is (from, to) with 0 <= from <= to <= 1, as parts of the whole job")
    place(horizon + side, dx: way * a * width, rect(width: (b - a) * width, height: height, radius: height / 2, fill: bar-fill))
  }
})

// The opening words of a subentry title that only say where it sits, in grey, so the bold
// part is the team itself:  #subentry[#lead[Product] · Later team][2022 – 2023]
// Keep the "·" outside: inside the grey part, Apple's PDF reader (Preview, copy and paste on
// a Mac) breaks the heading into two lines there.
#let lead(body) = text(fill: lead-colour, weight: "regular", body)

// Team, product or promotion inside one employer: lighter than entry.
// Use it under an entry when one job had several distinct parts. Optional `bar` draws a span
// bar beside the title:  #subentry(bar: ((0.6, 1),))[Team][2023 – 2026]
#let subentry(title, dates, bar: none) = block(above: 11pt, below: 7pt, sticky: true)[
  #set par(justify: false)
  #dated(dates, fill: faint, style: "italic")[#text(weight: "bold", size: 0.95em, title)#if bar != none [#h(8pt)#span-bar(bar)]]
]

// A second, earlier stretch of the same subentry. Put it right after the subentry line; its
// dates then sit under the first range:
//   #subentry[Team][2022 – 2023]
//   #also[and earlier from another group][2019 – 2021]
#let also(note, dates) = block(above: 0.68em, below: 7pt, sticky: true)[
  #set par(justify: false)
  #dated(dates, fill: faint, style: "italic", text(size: 0.95em, note))
]

// Single-line item with its date (courses, certificates, earlier jobs).
// Under an entry that carries the overall dates, write #row(sub: true)[...][...] so the row's
// dates are styled like team dates, its bold opening turns grey, and the entry's own line
// stands out.
#let row(body, dates, sub: false) = block(spacing: 0.74em)[#if sub {
  // the bold opening of a sub row (the employer) is shown like `lead`
  show strong: it => { show link: set text(fill: lead-colour); lead(it.body) }
  dated(dates, body, fill: faint, style: "italic")
} else { dated(dates, body) }]

// Skills line: the label opens the line in bold.
#let skill(label, body) = block(spacing: 0.8em)[*#label*#(if right-to-left { "\u{200F}" } else { "" }) #h(0.4em) #body]

// A level on a scale, where the original shows one (language dots, skill bars):
//   #skill[Spanish][#level(4, of: 5)]
// The figure is always printed, so the value survives copying and printing in black and white;
// `level-style` adds dots or a bar before it.
#let level(value, of: 5) = {
  // A wrong figure fails the build: a silent fix would print something the source does not say.
  assert(type(of) == int and of > 0, message: "#level: `of` must be a whole number above 0")
  assert(value >= 0 and value <= of, message: "#level: the value must be between 0 and `of`")
  let figure = text(fill: muted, size: 0.9em, [#value/#of])
  let drawing = box({  // one box for the marks and their figure: a line never breaks between them, which would put the figure beside the next level's marks
  if level-style == "dots" and of <= 10 {  // a longer scale would be a row of dots breaking across lines: the figure alone says it
    // Dots have no direction of their own: beside Latin words in a right-to-left CV they
    // would run the other way. The marks keep them in the document's direction.
    let mark = if right-to-left { "\u{200F}" } else { "" }
    mark
    box({  // one box: a line never breaks inside the scale, where two dots at a line's end would read as "2"
      for i in range(of) {
        let part = calc.clamp(value - i, 0, 1)
        box(width: 0.62em, height: 0.62em, baseline: -0.02em, {
          circle(width: 100%, fill: bar-track)
          place(top + start, box(width: part * 100%, height: 100%, clip: true, align(start, circle(width: 0.62em, fill: accent))))
        })
        h(0.22em)
      }
    })
    mark
    box(width: 0.3em)
  } else if level-style == "bar" {
    let mark = if right-to-left { "\u{200F}" } else { "" }  // as for the dots: stay in the document's direction
    mark
    box(width: 18mm, height: 3.6pt, baseline: -0.22em, {
      place(horizon + start, rect(width: 100%, height: 100%, radius: 1.8pt, fill: bar-track))
      place(horizon + start, rect(width: value / of * 100%, height: 100%, radius: 1.8pt, fill: accent))
    })
    mark
    box(width: 0.5em)
  }
  figure
  })
  // Inside #keep-order the names run left to right, so the marks stand after their name and fill from the left too.
  if not right-to-left { drawing } else { said([#value/#of]) + context { set text(dir: ltr) if in-keep-order.get() > 0; drawing } }
}

// Short items the original shows as boxes or pills (strengths, keywords):  #tags[C++][SQL][Kafka]
// In a right-to-left CV each item keeps its own direction ("C++", not "++C"). Elsewhere nothing
// is added: the marks would sit in the PDF's text round every keyword.
#let own-direction(t) = if right-to-left [\u{2068}#t\u{2069}] else { t }
#let tags(..items) = if items.pos().any(t => t == [] or t == [ ]) {
  panic("#tags: an item is empty; it would print a comma with nothing beside it")
} else if tag-style == "chips" {
  items.pos().map(t => box(inset: (x: 5pt, y: 2.5pt), outset: (y: 1pt), radius: 3pt, stroke: 0.5pt + rule-colour, text(size: 0.93em, own-direction(t)))).join(h(4pt))  // each item in its own direction: "C++" in a right-to-left CV
} else { items.pos().map(own-direction).join([#drawn[,] ]) }

// Parts of a whole, where the original shows a pie, ring or stacked bar:
//   #shares[Client work][12][Teaching][5][Writing][3]
// Labels and sizes alternate, in the original's order. Every label is printed as text;
// `chart-style = "bar"` draws a stacked bar above them. The sizes are printed only with
// `#shares(values: true)[...]`: an original that draws slices without figures does not state them.
// A size is printed as it is typed, so type it as the original prints it: [45%], [12,5].
#let shares(values: false, ..items) = {
  let p = items.pos()
  // A label without a size would be dropped without a trace, so it fails the build instead.
  assert(p.len() > 0 and calc.even(p.len()), message: "#shares: labels and sizes must alternate, [Label][8][Label][2]; one is missing")
  for i in range(0, p.len(), step: 2) { assert(words-of(p.at(i)).trim() != "", message: "#shares: a label is empty; write [Label][8]") }
  // Typst prints a typed "-1" with a true minus sign; read back as "-1" so the rule below answers it.
  let size-of(c) = words-of(c).trim().replace("\u{2212}", "-")
  for i in range(1, p.len(), step: 2) { assert(size-of(p.at(i)).match(regex("^[1-9][0-9]{0,2}(([.][0-9]{3})+|,[0-9]{3})[ \u{a0}]?%?$")) == none, message: "#shares: \"" + size-of(p.at(i)) + "\" can be read two ways, as thousands or as a decimal. Write the size without the separator if it is thousands (1234), or with fewer or more decimals (1.2340)") }
  for i in range(1, p.len(), step: 2) { assert(size-of(p.at(i)).match(regex("^-?([0-9]+([.][0-9]+)?|[0-9]+,[0-9]{1,2}|0,[0-9]+|[1-9][0-9]{0,2}(,[0-9]{3})+([.][0-9]+)?)[ \u{a0}]?%?$")) != none, message: "#shares: a size is a plain number in the figures 0 to 9 ([8], [2.5], or as the original prints it: [45%], [12,5]), not \"" + size-of(p.at(i)) + "\"") }
  let parts = range(0, p.len() - 1, step: 2).map(i => (p.at(i), float(size-of(p.at(i + 1)).trim(regex("[ \u{a0}]?%"), at: end).replace(regex("^(-?[1-9][0-9]{0,2})((,[0-9]{3})+)"), m => m.captures.at(0) + m.captures.at(1).replace(",", "")).replace(",", "."))))  // "1,200" is twelve hundred, "12,5" twelve and a half
  assert(parts.all(x => x.at(1) >= 0), message: "#shares: a size cannot be negative")
  let total = parts.map(x => x.at(1)).sum(default: 0.0)
  assert(total > 0, message: "#shares: the sizes add up to nothing")
  // One hue from full strength to pale, so the parts differ in lightness and survive
  // greyscale. Neighbours take shades from opposite halves of that range (1st, 5th, 2nd, 6th
  // of eight): next to each other, two close shades read as one slice.
  let shade(i) = if calc.even(i) { int(i / 2) } else { calc.ceil(parts.len() / 2) + int((i - 1) / 2) }
  let tint(i) = color.mix((accent, 100% - shade(i) * 70% / calc.max(parts.len() - 1, 1)), (white, shade(i) * 70% / calc.max(parts.len() - 1, 1)))
  let entry(i, mark) = [#if mark { box(width: 0.62em, height: 0.62em, baseline: -0.02em, radius: 1.5pt, fill: tint(i)); h(0.45em) }#parts.at(i).at(0)#if values [ #text(fill: muted, size: 0.9em, [#p.at(2 * i + 1)])]]
  if chart-style == "bar" {
    block(below: 0.7em, grid(columns: parts.map(x => x.at(1) * 1fr), column-gutter: 1pt,
      ..range(parts.len()).map(i => rect(width: 100%, height: 5pt, fill: tint(i)))))
    stack(spacing: 0.62em, ..range(parts.len()).map(i => entry(i, true)))
  } else { list(..range(parts.len()).map(i => entry(i, false))) }
}

// Technologies line closing a job: no bullet, quieter than the achievements above it.
// Write it after the last bullet of an entry:  #tech[Java, C++, Git]
#let tech(body) = block(above: 0.85em, text(fill: muted, size: 0.93em, body))

// Small print at the bottom of the last page (for example a data-processing consent clause).
// (Not weak here: a weak space before the stretch below would be dropped.)
// On a full page a fixed gap keeps it off the last line; alone on a new page it still stands at the bottom.
#let footnote-line(body) = [#v(0.8em, weak: false)#align(bottom, text(size: 8pt, fill: muted, body))]

// ---------- icons ----------
// Small inline icons that take the muted colour. Six are available: icon-phone, icon-mail,
// icon-linkedin, icon-github, icon-pin (location) and icon-link (website).
// They are the files in icons/classic/, drawn in #5a5a5a on a 24 by 24 viewBox; that grey is
// replaced with the muted colour when the CV is built.
// In a right-to-left line an icon between two Latin items (an email, then "LinkedIn") would be
// carried along with them and land beside the wrong one; the mark before it keeps it in the
// line's own direction, at the right of the item it belongs to.
#let icon-file(name, height: 0.85em) = (if right-to-left { "\u{200F}" } else { "" }) + box(baseline: 12%, height: height, image(
  bytes(read("icons/classic/" + name + ".svg").replace("#5a5a5a", muted.to-hex())),
  format: "svg",
))
#let icon-phone = icon-file("phone")
#let icon-mail = icon-file("mail")
#let icon-linkedin = icon-file("linkedin")
#let icon-github = icon-file("github")
#let icon-pin = icon-file("pin")
#let icon-link = icon-file("link")
