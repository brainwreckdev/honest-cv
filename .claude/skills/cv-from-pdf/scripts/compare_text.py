#!/usr/bin/env python3
"""Compare the words of two PDFs: the CV someone gave you and the one built from cv.typ.

    python3 compare_text.py ORIGINAL.pdf BUILT.pdf [--source cv.typ]
    python3 compare_text.py --source cv.typ      (before the first build: only looks for lines that read files)

With --source the original's characters are also compared with the text of cv.typ as typed
(figures, letters and signs by count): that text has no page order, page footer or doubled
marks, which the text read back from a built PDF has.

Prints what is in the original but not in the rebuilt CV (content that was dropped or
retyped wrongly) and what is only in the rebuilt CV (content that was added). Numbers, dates,
email addresses and URLs are listed first, because a wrong digit matters most.

Layout, order and line breaks are ignored on purpose: only the set of words is compared, with
counts (for Chinese and Japanese, which have no spaces, the set of characters). Brackets, commas, other punctuation (! ? :), a hyphen between letters and a dash at
a word's end or standing alone are not compared, nor is a full stop at a word's end ("etc.", "St."). A word both files have is then compared as written: a sign before it ("~30%", "<5",
"-5%", "$2M", "#1", ".NET"), a hyphen before a figure ("1-2", "F-16"; not "10-fold", whose
hyphen text tools drop when the line ends there) and its capitals.

Not seen at all: a figure raised or lowered by the typeface or by position rather than typed
as a raised character (an exponent, a footnote mark). Text tools give "10⁶" set that way as
"106" in both files, so look for raised figures on the page itself. Needs Poppler (`pdftotext`) on PATH.
"""
import collections
import re
import shutil
import subprocess
import sys
import unicodedata


SHOWN = {}
CURRENCY = "".join(chr(i) for i in range(0xA0, 0x10000) if unicodedata.category(chr(i)) == "Sc")  # every currency sign but $, which SIGNS has
SIGNS = "~$<>=≤≥≈±#+.-"  # after every dash has become a hyphen
MARKS = "\u0300-\u036f\u0483-\u0489\u0591-\u05c7\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed\u0900-\u0903\u093a-\u094f\u0951-\u0957\u0962\u0963\u0980-\u0dff\u0e31-\u0e3a\u200c\u200d"


def pdf_text(path):
    if not shutil.which("pdftotext"):
        sys.exit("Need pdftotext (brew install poppler / apt install poppler-utils).")
    out = subprocess.run(["pdftotext", path, "-"], capture_output=True)
    if out.returncode:
        sys.exit(f"Cannot read {path}: " + out.stderr.decode("utf-8", "replace").strip())
    return out.stdout.decode("utf-8", "replace")


# What a figure may carry after it, before a minus given at its end in right-to-left text:
# "5%", "5$", "5ms", "5°C", "5MB/s", "5μs", "5bytes". Letters of any left-to-right script.
UNIT = r"(?:[°′%%\u066a‰‱$%s]|[^\W\d_\u0590-\u08ff\ufb1d-\ufefc]|/(?=[^\W\d_\u0590-\u08ff\ufb1d-\ufefc])){0,10}" % CURRENCY
COUNTED = "~*#%^&§°\\`‰‱′″〜†‡¶;\u066a"  # and every maths and currency sign: see signs()


AR_MARK, AR_LETTER = "\u064b-\u0652\u0670", "\u0621-\u064a\u066e-\u06d3"


def arabic_marks(text):
    """Arabic text without its marks (shadda, tanween, the short vowels), and the marks counted.

    A PDF gives a marked letter back in several ways: the mark and its letter twice
    ("محّمّم" for "محمّ"), a space before the mark or after the letter, the mark before or
    after the letter it follows. One build differs from the next in this, and from the
    original. So words are compared without the marks, a word is not cut at one, and the
    marks are compared by how many there are of each."""
    text = re.sub(r"([%s]+)([%s])\1\2" % (AR_MARK, AR_LETTER), r"\2\1", text)  # one mark or two ("ِّ")
    text = re.sub(r"[ \t]+(?=[%s])" % AR_MARK, "", text)
    # Not after a tanween, which ends a word (but "ًا": the alef after it is the word's last letter).
    text = re.sub(r"([%s][%s]*[\u064e-\u0652\u0670])[ \t]+(?=[%s])|([%s]\u064b)[ \t]+(?=[\u0627\u0649])" % (AR_LETTER, AR_MARK, AR_LETTER, AR_LETTER), lambda m: m.group(1) or m.group(2), text)
    count = collections.Counter("Arabic mark " + unicodedata.name(c, "").replace("ARABIC ", "").lower() for c in re.findall("[%s]" % AR_MARK, text))
    return re.sub("[%s]" % AR_MARK, "", text), count


def signs(text):
    """How often each sign that carries meaning stands in the text, wherever it stands."""
    # A raised or lowered figure ("10⁶", "CO₂", a footnote mark) is counted as itself: once
    # flattened, "10⁶" reads 106.
    small = collections.Counter(c for c in text if unicodedata.decomposition(c).startswith(("<super>", "<sub>")))
    small += arabic_marks(re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", text))[1]
    text = re.sub(r"(?<=\d)(?=[\u00bc-\u00be\u2150-\u215e])", " ", text)  # "1½" is one and a half, not "11/2"
    text = unicodedata.normalize("NFKC", text).replace("\u223c", "~").replace("\u2212", "-").replace("\u2044", "/")  # the "about" sign LaTeX prints; a minus is a hyphen and a fraction slash a slash here
    # A minus before or after a figure, with no letter or figure on its other side ("−5", and
    # "5−" as right-to-left text gives it): counted apart from the hyphens of words and ranges.
    minus = collections.Counter({"- or \u2212 touching a figure on one side only (a minus, or the dash of a range)": len(re.findall(r"(?<![^\W_\u3005-\u3007\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff])(?<!\d[年月日])(?<!\d [年月日])(?<![°′%%\u066a‰‱$%s])-(?=[%s$]?\.?\d)|\d%s-(?![^\W_])(?![°′%%\u066a‰‱$%s])(?!\.\d)" % (CURRENCY, CURRENCY, UNIT, CURRENCY), re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", " ", text))),
                                 "/ at a line's start before a space (a term list's mark)": len(re.findall(r"(?m:^[ \t\f]*(?:[•◦‣–*-]|\d+[.)])?[ \t]*/(?=[ \t]))", text)),
                                 })
    # What a path starts with, each kind counted by itself: "/", "./", "../", "../../".
    plain = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", " ", text)  # direction marks (#keep-order writes them) stand where a space would
    opening = "\u3005-\u3007\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\\s(\\[{<~`\"'=:,;\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb"  # what may stand before a path: a space, a bracket, a quote of any kind
    minus += collections.Counter("a dash between two amounts (\"$5-$10\")" for _ in re.findall(r"\d[-\u2010-\u2015\u2212][$%s]" % CURRENCY, plain))
    minus += collections.Counter("an apostrophe before a figure (\"'19\")" for _ in re.findall(r"(?<![\w'\u2018\u2019])['\u2018\u2019](?=\d)", plain))  # Typst sets a typed ' before a figure as an opening quote: the same sign
    minus += collections.Counter("a slash before ~ (\"/~name\")" for _ in re.findall(r"/~", plain))
    minus += collections.Counter("a slash beside a currency sign (\"$/GB\")" for _ in re.findall(r"[$%s]/|/[$%s]" % (CURRENCY, CURRENCY), plain))
    minus += collections.Counter('a path starting with "%s"' % p for p in re.findall(r"(?<![^%s])((?:\.{1,2}/)+|/)(?=[.\w])" % opening, plain))
    # Right-to-left text gives a path's start after its first word: "./deploy" as "deploy/.", "/api" as "api/".
    # Only in a line with right-to-left letters; a bare "/" not where the line breaks inside "CI/CD".
    # An address ending in a slash is another address than the one without it.
    minus["/ ending an address (\"example.org/\")"] += len(re.findall(r"(?<!\S)\S*(?:\.|://)\S*\w/(?=[\s)\]>},.;:!?\"'\u201c\u201d\u2018\u2019\u00bb]|$)(?![ \t]*\n[ \t]*\w)", plain))
    lines = plain.split("\n")
    for i, line in enumerate(lines):
        if not re.search(r"[\u0590-\u08ff\ufb1d-\ufefc]", line):
            continue
        for m in re.finditer(r"(?<=[\w.])((?:/\.{1,2})+|/)(?![\w/.])", line):
            if m.group(1) == "/" and not line[m.end():].strip() and i + 1 < len(lines) and re.match(r"[ \t]*\w", lines[i + 1]):
                continue
            minus['a word followed by "%s" (in right-to-left text, a path starting with it)' % m.group(1)] += 1
    # "So": stars, ticks, filled and empty circles, ®, ™. A level given as "★★★☆☆" has no words.
    # Not one such sign alone at a line's start: that is a list's bullet, drawn differently in each file.
    marks = collections.Counter(c for line in text.split("\n") for c in re.sub(r"^[\s\u200e\u200f\u202a-\u202e\u2066-\u2069]*\S(?=\s|$)", "", line) if unicodedata.category(c) == "So" and c not in COUNTED)  # "°" is counted below
    return collections.Counter(c for c in text if c in COUNTED or unicodedata.category(c) in ("Sm", "Sc")) + small + minus + marks


def tokens(text, forms=None):
    text = re.sub(r"(?<=\d)(?=[\u00bc-\u00be\u2150-\u215e])", " ", text)  # "1½" is one and a half, not "11/2"
    text = unicodedata.normalize("NFKC", text)  # ligatures, full-width forms
    text = text.replace("­", "").replace("\u223c", "~").replace("\u2044", "/")  # soft hyphens; the "about" sign LaTeX prints; "½" is 1⁄2 after NFKC, a slash like any other
    # A line with right-to-left letters gives what stands round a figure in the order of the
    # page, not of reading: Arabic's percent before its figure ("%50", "٪٥٠"), and a sign
    # written before the figure after it, its two characters exchanged ("99.9%=>" for ">=99.9%").
    def as_read(line):
        if not re.search("[\u0590-\u08ff\ufb1d-\ufefc]", line):
            return line
        # A sign of a #keep-order piece comes cut off its figure, the word before the piece between
        # them: mark, "=> ", mark, the word, mark, "99.9% ", mark. Put back as read: the word, ">=99.9%".
        # A Hebrew prefix's hyphen before the piece ("מ-") comes after the figure: not its minus.
        # A bracket or quote round the piece stands beside each half: "=>)", mark, the word, mark, "99.9%(".
        edge = "()\\[\\]{}\x22'\u201c\u201d\u2018\u2019\u00ab\u00bb \t"
        line = re.sub(r"\u202b(=?[<>]|[≤≥≈~])[%s]*\u2069([^\u202a-\u202e\u2066-\u2069]*)\u202c([^\s%s]+?)[-%s]*\u2066" % (edge, edge, edge), lambda m: m.group(2).strip() + " " + m.group(1)[::-1] + m.group(3) + " ", line)
        line = re.sub(r"(?<![\w%\u066a])([%\u066a])(\d[\d.,\u066b\u066c]*)", r"\2\1", line)
        # An apostrophe before a figure ("'19") comes with a mark and a space between, or after the figure.
        line = re.sub(r"(?<![\w'\u2018\u2019])(['\u2018\u2019])[\u202a-\u202e\u2066-\u2069 ]+(?=\d)", r"\1", line)
        line = re.sub(r"(?<![\w.,'\u2018\u2019])(\d+)(['\u2018\u2019])(?=[\s\u202a-\u202e\u2066-\u2069]|$)", r"\2\1", line)
        # A leading dot and a sign of the figure stand between it and the sign before it: "05.<" is "<.05", "5-=<" is "<=-5".
        return re.sub(r"((?:[$%s])?\d(?:[\d.,/\u066b\u066c]*\d)?%s)(\.?)([+\-\u2212±]?)(=?[<>]|[≤≥≈~])(?=[\s\u202a-\u202e\u2066-\u2069()\[\]{}\x22'\u201c\u201d\u2018\u2019\u00ab\u00bb.,;:!?]|$)" % (CURRENCY, UNIT), lambda m: m.group(4)[::-1] + m.group(3) + m.group(2) + m.group(1), line)
    text = "\n".join(as_read(line) for line in text.split("\n"))
    # In a right-to-left line a sign before a figure can come out with a mark and a space
    # between the two ("~", mark, " 30%"), or without, as the line breaks: the same "~30%".
    text = re.sub(r"(?<=[~$<>=≤≥≈±#+])[\u202a\u2066] (?=[\w$%s])" % CURRENCY, "", text)
    text = re.sub("[\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", text)  # direction marks round right-to-left lines
    text = arabic_marks(text)[0]
    # Arabic's own decimal point and thousands mark are a number's, as "." and "," are: "١٫٥" is not "٥٫١".
    text = re.sub(r"\u066b(?=\d)", ".", text)  # also "٫٥", a half
    text = re.sub(r"(?<=\d)\u066c(?=\d)", ",", text)
    # Letters only: Arabic-Indic figures and their signs are figures, split from words like any others.
    rtl = "\u0590-\u065f\u066e-\u06ef\u06fa-\u08ff\ufb1d-\ufefc"  # a right-to-left prefix's hyphen before a Latin word ("ב-Python") joins nothing
    right_to_left = len(re.findall("[%s]" % rtl, text)) * 5 > len(re.findall(r"[^\W\d_]", text))
    # In a line with right-to-left letters a number's minus is given after it ("5−", "5%-",
    # "5$-"): put it back in front, or it would pass for a prefix's hyphen or a dash and be
    # dropped. In every line of a right-to-left document (a date range stands on a line of its
    # own), and in any other document line by line: a mostly English CV can hold a Hebrew sentence. The number may touch the right-to-left word before it, stand in a list, or
    # follow the sentence's full stop, which is given before it (".12%−").
    minus_after = re.compile(r"(?<![^\W%s])(?<!\d[.,/:-])(\.?)((?:[%s$])?\d[\d.,/]*%s)[-\u2212](?=[\s.,;:!?()\[\]{}\x22'\u201c\u201d\u2018\u2019\u00ab\u00bb%s]|$)" % (rtl, CURRENCY, UNIT, rtl))
    text = "\n".join(minus_after.sub("\\1 -\\2 ", line) if right_to_left or re.search("[%s]" % rtl, line) else line for line in text.split("\n"))
    # A figure or a Latin word beside a right-to-left word is a word of its own: text tools put
    # only a direction mark between them in one layout and a space in another ("2017דצמבר").
    # The same for what such a word carries: "30%", "C++", "C#", ".NET", "$5", "Café".
    other = r"[^\W_%s]" % rtl  # a letter or figure that is not right-to-left
    text = re.sub(r"(?<=[%s])(?=[.$~#+<>=%s]{0,3}%s)|(?<=%s)(?=[%s])|(?<=%s[%%+#.$%s])(?=[%s])|(?<=%s[+#][+#])(?=[%s])" % (rtl, CURRENCY, other, other, rtl, other, CURRENCY, rtl, other, rtl), " ", text)  # "50₪" beside a Hebrew word keeps its sign
    text = re.sub(r"(?<=[%s])[-\u2010\u2011\u05be](?=\s*[^\s%s])|(?<=[^\W\d_%s])[-\u2010\u2011\u05be](?=\s*[%s])" % ((rtl,) * 4), " ", text)
    # Words broken across lines; not in a right-to-left line, where a prefix's hyphen ("ב-Python")
    # is given at the line's end and what follows is the next line.
    # The same for a line that ends at a slash or a dash inside a word ("CI/" + "CD", "2019–" + "2021").
    text = re.sub(r"([\w+#])([-/\u2010-\u2015\u2212])\n[ \t]*(\w)", lambda m: m.group(0) if m.group(2) != "/" and re.search(r"[\u0590-\u08ff\ufb1d-\ufefc]", text[text.rfind("\n", 0, m.start()) + 1:m.start()])
                  else m.group(1) + m.group(2) + m.group(3), text)  # a slash is no prefix's hyphen: joined in any line
    text = re.sub(r"[‐-―−]", "-", text)  # every dash becomes a hyphen
    # Chinese and Japanese are written without spaces and a line may end after any character,
    # so a run of them is no word: each character is compared on its own.
    text = re.sub(r"(?:(?<=\d[年月日])|(?<=\d [年月日]))-(?=\d)", " - ", text)  # "2019年-2021年": a range's dash, not the minus of the year after it ("温度-5" keeps its minus)
    text = HAN.sub(r" \g<0> ", text)
    text = re.sub(r"[‘’“”]", "'", text)
    # In a right-to-left line a sentence's full stop is given before the Latin word that ends
    # it (".Angular"): there a dot before a word is not a leading dot.
    # Such a sentence may wrap, so this holds for the whole of a right-to-left document (one where
    # at least a fifth of the letters are; a Hebrew name in an English CV does not make it one).
    if right_to_left:
        text = re.sub(r"(?<![\w.])\.(?=[^\W\d])", " ", text)  # not before a figure: ".5" is not "5"
    # Keep things like c++, c#, 12%, 03/2022, name@host, node.js together.
    # Vowel signs and other combining marks belong to their word: without them Hindi, Hebrew
    # with points and Thai would be cut into pieces at every such sign.
    # A sign standing directly before a word ("~30%", "<5", "-5%", "$2M", "#1", ".NET") is taken
    # with it: it does not make another word, but losing it changes what the CV says.
    found = re.findall(r"(?:(?:(?<![\w.@])[" + CURRENCY + SIGNS + r"]{1,5}|[~<>=≤≥≈±]{1,2}[-+.$" + CURRENCY + r"]{0,3})(?=[\w" + MARKS + r"]))?[\w@" + MARKS + r"](?:[\w@.+#%\u066a/'" + MARKS + r"-]|(?<=\d),(?=\d))*(?:[$" + CURRENCY + r"](?!\w))?", text)  # "12,5" is one number, not "12" and "5"; "50€" keeps its sign
    # Hyphens inside a word are dropped for the comparison, because a compound broken at the end
    # of a line ("cross-" / "module") cannot be told from a hyphenated word. SHOWN keeps a
    # readable spelling for the report. "Maßnahmen" printed in capitals is MASSNAHMEN, so the
    # words are compared without regard to case.
    counter = collections.Counter()
    for t in found:
        sign = re.match("[" + re.escape(CURRENCY + SIGNS) + "]*", t).group(0)  # "-$5M": every sign before the word
        after = re.search("[$" + CURRENCY + "]$", t)  # "50€": the sign is not part of the word, but of how it is written
        after = after.group(0) if after and len(t) > len(sign) + 1 else ""
        body = t[len(sign):len(t) - len(after)]
        word = body.rstrip(".'-/").lstrip("'/")
        # A path's closing slash is part of it: "api/v1/" is another route than "api/v1".
        after = ("/" if word and body.rstrip(".'-").endswith("/") else "") + after  # also "api/" and "example.org/"
        key = word.strip(".'-/").casefold().replace("-", "")
        if key:
            counter[key] += 1
            if len(word) >= len(SHOWN.get(key, "")):
                SHOWN[key] = word.strip(".'-/").casefold()
            if forms is not None:
                # The same word as it is written: its sign, a leading dot, a hyphen between
                # two figures ("1-2" is not "12"), and its capitals.
                # In an address every hyphen counts ("a-b@x.org" is another mailbox than "ab@x.org",
                # "my-site.com" another site than "mysite.com").
                written = sign + (word if re.search(r"@|/|\.[^\W\d_]{2,}", word) else re.sub(r"(?<!\d)-(?!\d)|-(?=[^\W\d_])", lambda m: "-" if word[m.end():m.end() + 1].isupper() and m.start() and word[m.start() - 1].isdigit() else "", word)) + after
                forms.setdefault(key, collections.Counter())[written] += 1
    return counter


def written_differently(original, built):
    """Words both files have, written another way -> (signs and digits, capitals only)."""
    signs, capitals = [], []
    for key in sorted(set(original) & set(built)):
        a, b = original[key] - built[key], built[key] - original[key]
        if not a or not b:
            continue  # the count differs, which the word lists already show
        pair = (", ".join(sorted(a)), ", ".join(sorted(b)))
        # Capitals only: the same letters in small ones. "MASSNAHMEN" for "Maßnahmen" is that
        # too (ß has no capital in most typefaces), "Mass" for "Maß" is another spelling.
        def small(x):
            return x.casefold() if x.isupper() else x.lower()
        # Occurrence by occurrence: "MASS, Maß" against "Mass, Mass" is one change of capitals
        # and one of spelling. What is left over on one side only (the word stands more often
        # there) is capitals if it is some form of the other side in other capitals.
        def alike(x, y):
            return small(x) == small(y) or (x.casefold() == y.casefold() and (x.isupper() or y.isupper()))
        left, right = list(a.elements()), list(b.elements())
        # The largest pairing there is, so the order of the words does not decide: "mass, Maß"
        # against "MASS, Mass" pairs Maß with MASS and mass with Mass.
        pair_of = {}  # index in right -> index in left
        def place(i, seen):
            for j, y in enumerate(right):
                if j not in seen and alike(left[i], y):
                    seen.add(j)
                    if j not in pair_of or place(pair_of[j], seen):
                        pair_of[j] = i
                        return True
            return False
        for i in range(len(left)):
            place(i, set())
        left = [x for i, x in enumerate(left) if i not in pair_of.values()]
        right = [y for j, y in enumerate(right) if j not in pair_of]
        same_but_case = not (left and right) and all(any(alike(x, y) for y in b) for x in left) and all(any(alike(x, y) for x in a) for y in right)
        (capitals if same_but_case else signs).append(pair)
    return signs, capitals


def is_fact(token):
    return bool(re.search(r"\d|@|\.(com|org|net|io|dev)\b|/in/", token))


def report(title, counter):
    facts = sorted(t for t in counter if is_fact(t))
    words = sorted(t for t in counter if not is_fact(t))
    print(f"\n{title}: {sum(counter.values())} occurrence(s), {len(counter)} distinct")
    if facts:
        print("  numbers, dates, addresses:")
        for t in facts:
            print(f"    {SHOWN[t]}" + (f"  x{counter[t]}" if counter[t] > 1 else ""))
    if words:
        print("  words:")
        line = "    "
        for t in words:
            item = SHOWN[t] + (f" x{counter[t]}" if counter[t] > 1 else "")
            if len(line) + len(item) > 96:
                print(line.rstrip())
                line = "    "
            line += item + "  "
        print(line.rstrip())


def title_of(path):
    """The PDF's Title field: a CV built by the template carries its footer's words there ("Name — CV")."""
    if not shutil.which("pdfinfo"):
        return ""
    out = subprocess.run(["pdfinfo", path], capture_output=True).stdout.decode("utf-8", "replace")
    found = re.search(r"(?m)^Title:[ \t]*(.*)$", out)
    return found.group(1).strip() if found else ""


def without_footer(text, title):
    """A template-built CV's text without the footer the template prints on each page
    ("Name — CV", "1 / 2"), and the lines taken out.

    Left in, the footer's words would stand for the same words lost from the text: a name
    in the footer for a company of that name dropped from a job. Only a line that is
    exactly the footer is taken, once a page: the words of the PDF's own Title field
    (in either order of its halves, as right-to-left text gives them), and that page's
    own number over the number of pages. A date such as "09/2010" is neither. A footer of
    the name alone (a CV with no title word) is taken only as one of the two last lines of a
    page, so the header's name stays."""
    marks = "[\u200e\u200f\u202a-\u202e\u2066-\u2069]"
    clean = lambda x: re.sub(r"\s+", " ", re.sub(marks, "", x)).strip()
    # Known by its letters: right-to-left text gives the two halves in either order, an Arabic
    # name with its letters exchanged ("بالل" for "بلال") or a marked one doubled.
    letters = lambda x: sorted(re.sub(r"[\W_]", "", arabic_marks(clean(x))[0].casefold()))
    wanted_name = letters(title) if " — " in title else None
    alone = letters(title) if title and " — " not in title else None
    pages = [page for page in text.split("\f")]
    count = len([page for page in pages if page.strip()])
    # Page numbers only when every page carries its own: one "1/2" alone is a line of the CV.
    numbered = count > 0 and all(any(clean(x).replace(" / ", "/") in (f"{n}/{count}", f"{count}/{n}") for x in page.split("\n"))
                                 for n, page in enumerate(pages, start=1) if page.strip())
    taken, out = [], []
    for n, page in enumerate(pages, start=1):
        rows = page.split("\n")
        drop = set()
        hits = [i for i, x in enumerate(rows) if wanted_name and "—" in x and letters(x) == wanted_name]
        if hits:
            drop.add(hits[-1])
        hits = [i for i, x in enumerate(rows) if numbered and clean(x).replace(" / ", "/") in (f"{n}/{count}", f"{count}/{n}")]
        if hits:
            drop.add(hits[-1])
        # The name alone as the footer (`kind: ""`): only at the page's end, one of its two last lines.
        if alone and len(rows) > 3:
            for i in [i for i, x in enumerate(rows) if x.strip() and i not in drop][-2 if hits else -1:]:
                if letters(rows[i]) == alone and sum(1 for x in rows if x.strip()) > 4:
                    drop.add(i)
                    break
        taken += [clean(rows[i]) for i in sorted(drop)]
        out.append("\n".join(x for i, x in enumerate(rows) if i not in drop))
    return "\f".join(out), taken


def title_strangers(title, original):
    """Words of the rebuilt PDF's Title ("Name — CV") that the original does not hold. They come
    from `cv.with(name: .., kind: ..)`, stand in every page's footer, and nothing else compares
    them with the original: the footer is taken out before the words are counted.

    A word must be a whole word of the original, accents included ("José" is not "Jose").
    An Arabic word is known by its letters, as the footer is: a PDF gives it with letters
    exchanged or a mark doubled. A Chinese, Japanese or Korean word may stand anywhere:
    such a header can join name and title with no space."""
    # Letters, figures and the marks that belong to letters (the vowel signs of Hindi); Arabic marks go, as everywhere here.
    plain = lambda x: "".join(c for c in arabic_marks(unicodedata.normalize("NFKC", x))[0].casefold() if unicodedata.category(c)[0] in "LMN")
    whole = plain(original)
    pieces = re.split(r"[\s|/\u00b7\u2022\u2013\u2014,;:()]+", original)  # "Name|Engineer", "Name—CV": a sign with no space parts words too
    known = {"".join(sorted(plain(w))) for w in pieces}
    words = {plain(w) for w in pieces}
    def held(w):
        if re.search("[%s]" % AR_LETTER, w):
            return "".join(sorted(w)) in known
        if re.search("[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", w):  # written without spaces
            return w in whole
        return w in words
    return [w for w in title.replace("—", " ").split() if plain(w) and not held(plain(w))]


def running_lines(text):
    """The original's own running header and footer (a name, a title, a page number at the top
    or bottom of every page), taken out, and the lines taken.

    Only one of the three first or three last lines of a page, standing in that place on
    three pages or more and on at least half of them, its figures aside ("Page 3 of 9").
    Everything taken is printed: a line of the CV that repeats so is then read by eye."""
    marks = "[\u200e\u200f\u202a-\u202e\u2066-\u2069]"
    key = lambda x: re.sub(r"\d+", "#", re.sub(r"\s+", " ", re.sub(marks, "", x)).strip())
    pages = text.split("\f")
    full = [p for p in pages if p.strip()]
    if len(full) < 3:
        return text, []
    def edges(page):
        rows = [i for i, x in enumerate(page.split("\n")) if x.strip()]
        return (rows[:3], rows[-3:]) if len(rows) > 8 else ([], [])
    seen = collections.Counter()
    for page in full:
        rows = page.split("\n")
        for side, part in enumerate(edges(page)):
            for k in {key(rows[i]) for i in part}:
                seen[(side, k)] += 1
    # A line of figures only is a page number in one of its usual forms, never "12." (a numbered item at a page's top).
    plain = lambda k: len(k) >= 4 if re.search(r"[^\W\d_]", k) else k in ("#", "# / #", "#/#", "- # -", "{ # }", "[#]", "(#)", "#|#", "# | #")
    wanted = {k for k, n in seen.items() if n >= 3 and 2 * n >= len(full) and plain(k[1])}
    taken, out = [], []
    for page in pages:
        rows = page.split("\n")
        drop = {i for side, part in enumerate(edges(page)) for i in part if (side, key(rows[i])) in wanted}
        taken += [key(rows[i]) for i in sorted(drop)]
        out.append("\n".join(x for i, x in enumerate(rows) if i not in drop))
    return "\f".join(out), taken


ICON_FONT = re.compile(r"(?i:awesome|dingbat|wingding|webding|fontello|icomoon|ionicon|glyphicon|material\W*(?:icons|symbols|design))"
                       r"|(?<![A-Za-z])[Ii]cons?(?![a-z])|(?<=[a-z])Icons?(?![a-z])")  # "Bootstrap-Icons", "FontIcons"; not a text face named "Lexicon"


def icon_pieces(path):
    """What the PDF draws in an icon font, as the text layer gives it: a map marker comes out as "½", an envelope as "#"."""
    if not shutil.which("pdftohtml"):
        return collections.Counter()
    out = subprocess.run(["pdftohtml", "-xml", "-i", "-q", "-nodrm", "-stdout", path], capture_output=True).stdout.decode("utf-8", "replace")
    import html
    fonts = {i for i, family in re.findall(r'<fontspec id="(\d+)"[^>]*family="([^"]*)"', out) if ICON_FONT.search(family)}
    found = collections.Counter()
    for font, inner in re.findall(r'(?s)<text [^>]*font="(\d+)"[^>]*>(.*?)</text>', out):
        if font in fonts:
            found.update(html.unescape(re.sub(r"<[^>]+>", "", inner)).split())
    return found


def without_icons(text, pieces):
    """The text without the icons' pieces, each as many times as an icon font draws it and only where it stands alone."""
    taken = collections.Counter()
    for piece, n in pieces.items():
        text, done = re.subn(r"(?<!\S)" + re.escape(piece) + r"(?!\S)", " ", text, count=n)
        if done:
            taken[piece] = done
    return text, taken


def raw_text(path):
    return subprocess.run(["pdftotext", "-raw", path, "-"], capture_output=True).stdout.decode("utf-8", "replace")


def line_end_hyphens(text, raw, known):
    """pdftotext's reading order drops a hyphen that ends a line and joins the two halves, a
    word broken there ("exam-ple") and a real hyphen ("well-known", "2019-2021") alike. Its
    -raw order keeps them. Each such place is decided by how `known` (cv.typ as typed, or
    the other file) writes the word: with the hyphen, it is put back; joined, it stays joined;
    neither or both, it is left as read and returned to be listed."""
    known = re.sub(r"\s*-\s*", "-", known.translate(FOLD).casefold())
    has = lambda w: re.search(r"(?<!\w)" + re.escape(w.casefold()) + r"(?!\w)", known) is not None
    pairs = collections.Counter(re.findall(r"(\w+)[-\u2010\u2011]\n[ \t]*(\w+)", raw))
    back, open_ = 0, []
    for (x, y), n in pairs.items():
        joined = r"(?<!\w)" + re.escape(x + y) + r"(?!\w)"
        if not re.search(joined, text):
            continue
        hyphen, whole = has(x + "-" + y), has(x + y)
        if hyphen and not whole:
            text, done = re.subn(joined, lambda m: x + "-" + y, text, count=n)
            back += done
        elif hyphen == whole or x[-1:].isdigit() or y[:1].isdigit() or any(
                "@" in w or "/" in w or re.search(r"\.[^\W\d]{2,}", w) for w in re.findall(r"\S*" + re.escape(x + y) + r"\S*", text)):
            # joined in `known` too, but in a figure or an address a hyphen is never the line's own: "2019-2021", "F-16", "my-site.example"
            open_.append(x + "-|" + y)
    return text, back, open_


QUOTES = "\"'\u2018\u2019\u201a\u201b\u201c\u201d\u201e\u201f\u00ab\u00bb\u2039\u203a\u2026\u300c\u300d\u300e\u300f"


def quotes_differ(text_a, text_b):
    """Quote marks, apostrophes and the ellipsis sign, each by its count: Typst turns a typed " or ' into the language's own marks."""
    a = collections.Counter(c for c in text_a if c in QUOTES)
    b = collections.Counter(c for c in text_b if c in QUOTES)
    a["..."] = len(re.findall(r"(?<!\.)\.\.\.(?!\.)", text_a))
    b["..."] = len(re.findall(r"(?<!\.)\.\.\.(?!\.)", text_b))
    return [(c, a[c], b[c]) for c in sorted(set(a) | set(b)) if a[c] != b[c]]


READERS = "std|pdf|image|icon-file|syntaxes|theme|cite|read|json|csv|yaml|toml|xml|cbor|plugin|eval|bibliography"
WORD = rf"(?<![\w-])(?:{READERS})(?![\w-])"
SUSPECT = re.compile(
    rf"#(?:{READERS})(?![\w-])"            # #image, #read, #std.read
    rf"|{WORD}\("                          # read("x") inside other code
    r"|\w\(\s*std\s*\)"                 # std handed on: dictionary(std)
    rf"|{WORD}\)\(|{WORD}\.with\b"         # (read)("x"), read.with("x")
    r"|\bsys\s*\.\s*inputs"
    r'|#(?:import|include)\b(?!\s*"style\.typ"\s*(?::|as\b|//|/\*|$))'  # any import but the template's own
    r'|(?<![\w#-])(?:import|include)\(|[({]\s*(?:import|include)\s*["@]')  # 'include (1) and (2)' and 'include "X"' are a CV's prose
CODE_LINE = re.compile(r"#(?:let|show|set|context)\b|#[({]|\$")


def source_calls(cv):
    """Lines of cv.typ that look as if they read a file, fetch a package or run text as code. A transcribed CV needs none of them.

    A plain rule, line by line, that does not read Typst: a reading function's name after `#` or
    before `(`, an import of anything but style.typ, and any such name on a line that defines or
    sets something or holds a formula. It errs towards stopping: "read() and write()" in a CV's
    text stops it until the bracket is escaped. It does not see a name passed on over several
    lines, put together from pieces ("re" + "ad") or handed to another function (.map(read)), nor an
    include that is not the first thing inside a bracket; it is a reminder to look, not a guard."""
    found = []
    try:
        lines = open(cv, encoding="utf-8", errors="replace").read().split("\n")
    except OSError as e:
        sys.exit(f"Cannot read {cv}: {e}")
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith("//"):
            continue
        plain = re.sub(r"\\.", "__", line)  # an escaped character is text, and so is the word it starts: \#read
        hit = SUSPECT.search(plain) or CODE_LINE.search(plain) and re.search(WORD + r'|(?<![\w#-])(?:import|include)(?:\s*["@]|\s+\()', plain)
        if hit:  # shown: the place itself, which in a long paragraph is far from the line's start
            found.append(f"line {n}: ..." + "".join(c for c in line[max(0, hit.start() - 50):hit.start() + 70] if c.isprintable()))
    return found


# ---------- figures, compared exactly ----------
# Every word with a digit in it is compared as it is written, with no list of forms that
# count as the same: what does not match is shown. The rules above know signs, units and
# currencies one by one, and a form they do not know can pass; this comparison knows none,
# so an unknown form is a line to explain, never a hidden difference.
BIDI = dict.fromkeys(list(range(0x202a, 0x202f)) + list(range(0x2066, 0x206a)) + [0x200e, 0x200f, 0x061c, 0xfeff, 0x00ad, 0x200b], " ")
FOLD = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2212\u05be\ufe63\uff0d"), "-")
FOLD[0x2044] = "/"
EDGE = "()[]{}\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb,;:!?\u00b7\u2022|\u3001\u3002"
HAN = re.compile("[\u3005-\u3007\u3040-\u30ff\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
RTL_LETTER = re.compile("[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufefc]")


def plainer(text):
    """Letters in their plain form (a ligature as its letters); a figure, raised or not, left as it is."""
    # "½" comes back from one PDF as that sign and from another as "1⁄2": the same. After a figure it stays apart ("1½" is not "11/2").
    text = re.sub(r"(\d?)([\u00bc-\u00be\u2150-\u215e\u2189])", lambda m: m.group(1) + ("&" if m.group(1) else "") + unicodedata.normalize("NFKC", m.group(2)), text)
    return "".join(c if c.isdigit() or unicodedata.category(c) == "No" else unicodedata.normalize("NFKC", c) for c in text).translate(FOLD)


def page_words(text):
    """Each word of the text with the marks of direction out, and whether its line has right-to-left letters."""
    out = []
    for line in plainer(text).replace("\f", "\n").split("\n"):
        rtl = bool(RTL_LETTER.search(line))
        for raw in HAN.sub(r" \g<0> ", line.translate(BIDI)).split():  # as in tokens(): unspaced, such a line would be one word up to wherever it wraps
            word = trimmed(raw, rtl)
            if word:
                out.append((word, rtl, raw))
    return out


def trimmed(word, rtl):
    word = word.strip(EDGE)
    return word if rtl else word.rstrip(".").rstrip(EDGE)  # a sentence's full stop, also after a closing quote mark; in a right-to-left line it may stand before the figure, and stays


def has_digit(word):
    return any(c.isdigit() or unicodedata.category(c) == "No" for c in word)


def blind(word):
    """A figure of a right-to-left line: its digits in their order, and what stands round them in any order ("5%-" is "-5%")."""
    at = [i for i, c in enumerate(word) if has_digit(c)]
    return word[at[0]:at[-1] + 1], "".join(sorted(c for c in word[:at[0]] + word[at[-1] + 1:] if c not in EDGE))  # a quote mark between a figure and its full stop is no part of it


def figures_differ(text_a, text_b):
    """(only in the first, only in the second, printed in pieces in one and whole in the other)."""
    a, b = page_words(text_a), page_words(text_b)
    left_a = [i for i, w in enumerate(a) if has_digit(w[0])]
    left_b = [i for i, w in enumerate(b) if has_digit(w[0])]

    def cancel(key_a, key_b):
        nonlocal left_a, left_b
        have = collections.defaultdict(list)
        for i in left_b:
            k = key_b(i)
            if k is not None:
                have[k].append(i)
        keep, used = [], set()
        for i in left_a:
            k = key_a(i)
            if k is not None and have.get(k):
                used.add(have[k].pop())
            else:
                keep.append(i)
        left_a, left_b = keep, [i for i in left_b if i not in used]

    cancel(lambda i: a[i][0], lambda i: b[i][0])
    # In a right-to-left line a sign stands before or after its figure as the line happens to break.
    cancel(lambda i: blind(a[i][0]), lambda i: blind(b[i][0]) if a and (b[i][1] or any(a[j][1] for j in left_a)) else None)
    # A figure broken at a line's end in one file ("10.1109/" and "TKDE.2017"), or a space gained or lost inside it.
    pieces = []

    def joins(words, left, other, other_left):
        gone = set(left)
        runs = collections.defaultdict(list)
        for n in (2, 3, 4):
            for i in range(len(words) - n + 1):
                run = range(i, i + n)
                if any(j in gone for j in run) and all(j in gone or not has_digit(words[j][0]) for j in run):
                    runs[trimmed("".join(words[j][2] for j in run), words[i][1])].append(run)
        keep = []
        for i in other_left:
            run = next((r for r in runs.get(other[i][0], []) if all(j in gone or not has_digit(words[j][0]) for j in r)), None)
            if run is None:
                keep.append(i)
            else:
                pieces.append((" ".join(words[j][0] for j in run), other[i][0]))
                gone -= set(run)
        return [i for i in left if i in gone], keep

    left_a, left_b = joins(a, left_a, b, left_b)
    left_b, left_a = joins(b, left_b, a, left_a)
    return collections.Counter(a[i][0] for i in left_a), collections.Counter(b[i][0] for i in left_b), pieces


# ---------- the original against cv.typ itself ----------
def source_text(cv):
    """The text of cv.typ as typed (style.typ records it): no page order, no footer, no doubled marks."""
    import os
    here = os.path.dirname(os.path.abspath(cv)) or "."
    cmd = ["--font-path", "fonts", "--ignore-system-fonts"]
    out = subprocess.run(["typst", "eval", "query(<cv-source>).first().value", "--in", os.path.basename(cv)] + cmd, cwd=here, capture_output=True)
    if out.returncode:
        err = out.stderr.decode("utf-8", "replace").strip().split("\n")  # Typst's message is the first line, whole; a source line under it can be very long
        sys.exit(f"Cannot read the text of {cv} (its style.typ must be this template's, which records it): " + "\n".join(err[:1] + [line[:160] for line in err[1:20]]))
    import json
    return json.loads(out.stdout.decode("utf-8"))


def kind_of(c):
    cat = unicodedata.category(c)
    if c.isdigit() or cat == "No":
        return "figures"
    if cat[0] in "LM":
        return "letters"
    if cat in ("Sc", "Sm") or c in "%\u066a\u2030#@&~^\u00b0*/\\<>=+":
        return "signs"
    return "other"


def characters(text):
    text = plainer(unicodedata.normalize("NFC", text)).translate(BIDI)  # "ć" typed as one character or as c with an accent: the same
    # Capitals aside: a heading the original prints in capitals is typed in ordinary case, and the words part reports a word whose capitals differ.
    return collections.Counter(c for c in unicodedata.normalize("NFC", text.casefold()) if not c.isspace())


def report_characters(original, source, kind=""):
    """Prints the difference by kind of character; says whether figures, letters or signs differ."""
    a, b = characters(original), characters(source)
    # The title word ("Curriculum Vitae") is typed as `kind:` and printed in the footer only: typed, where the original has it.
    b += characters(kind)
    serious = False
    print(f"\nCharacters of the original against cv.typ as typed: {sum(a.values())} and {sum(b.values())}.")
    for kind, note in (("figures", ""), ("letters", " (capitals aside)"), ("signs", " (currency, percent, maths, # @ & ~ * /)"),
                       ("other", " (bullets, dashes, commas, brackets, quotes: the template and the original draw these differently; not counted as a difference)")):
        gone = {c: n for c, n in (a - b).items() if kind_of(c) == kind}
        new = {c: n for c, n in (b - a).items() if kind_of(c) == kind}
        if not gone and not new:
            if kind != "other":
                print(f"    {kind}: the same")
            continue
        serious = serious or kind != "other"
        show = lambda d: "  ".join((c if kind != "other" or c.isprintable() else "U+%04X" % ord(c)) + (f" x{n}" if n > 1 else "") for c, n in sorted(d.items())[:60]) or "none"
        print(f"    {kind}{note}:\n        in the original only: {show(gone)}\n        in cv.typ only: {show(new)}")
    return serious


SCOPE = """
What this compared: the words of both files, by count, in any order; every word with a digit in it, exactly as written; signs, by their count in the whole text{source}.
What it did not: where on the page a word stands, or in which job; the order of words and of numbers (number_order.py reads pairs of numbers on one line); a figure raised by the typeface and not typed as a raised character; commas, brackets, colons and quotes away from figures; text inside images. Read the page images for these."""


def main():
    source = None
    if "--source" in sys.argv:
        at = sys.argv.index("--source")
        if at + 1 >= len(sys.argv):
            sys.exit(__doc__)
        source = sys.argv[at + 1]
        del sys.argv[at:at + 2]
    if len(sys.argv) != 3 and not (source and len(sys.argv) == 1):
        sys.exit(__doc__)
    calls = source_calls(source) if source else []
    if calls:  # before anything evaluates cv.typ: reading its text below runs it
        print(f"STOP: cv.typ holds {len(calls)} line(s) that look like code reading a file, fetching a package or running text as code. A transcribed CV needs none. "
              "If the original's text held these characters, they are text: escape them (\\#, read\\(, \\(include \"x\"). Explain each to the user before going on:")
        for x in calls:
            print("    " + x)
        print("Nothing was compared.")
        sys.exit(2)
    if len(sys.argv) == 1:
        print(f"No line of {source} looks like code reading a file. Nothing was compared.")
        return
    forms_a, forms_b = {}, {}
    text_a, text_b = pdf_text(sys.argv[1]), pdf_text(sys.argv[2])
    typed_text = source_text(source) if source else None
    raw_a, raw_b = raw_text(sys.argv[1]), raw_text(sys.argv[2])
    text_a, back_a, open_a = line_end_hyphens(text_a, raw_a, typed_text if source else raw_b)
    text_b, back_b, open_b = line_end_hyphens(text_b, raw_b, typed_text if source else raw_a)
    title = title_of(sys.argv[2])
    text_b, footer = without_footer(text_b, title)
    bare_a, footer_a = without_footer(text_a, title) if title and title_of(sys.argv[1]) == title else (text_a, [])
    same_template = bool(footer and footer_a)  # the original is a build of this template too, with the same footer
    if same_template:
        text_a = bare_a
    strangers = [] if same_template else title_strangers(title, text_a)
    named = " — " in title and any("—" in x for x in footer)  # the "Name — kind" line was printed and taken out; a page number alone says nothing of it
    kind = title.rsplit(" — ", 1)[1] if named and not same_template and not title_strangers(title.rsplit(" — ", 1)[1], text_a) else ""
    text_b += "\n" + kind  # `kind:` is printed in the footer only; the original has its words, so they count once
    text_a, running = (text_a, []) if same_template else running_lines(text_a)
    text_a, icons = without_icons(text_a, icon_pieces(sys.argv[1]))
    original, built = tokens(text_a, forms_a), tokens(text_b, forms_b)
    count_a, count_b = signs(text_a), signs(text_b)
    counts = [(c, count_a[c], count_b[c]) for c in sorted(set(count_a) | set(count_b)) if count_a[c] != count_b[c]]
    if sum(original.values()) < 30 and sum(built.values()) > 3 * sum(original.values()):  # a short original with a short rebuild is a short CV, not a scan
        print("The original has almost no extractable text. It is probably a scan: read the pages "
              "as images instead, and treat every transcribed number as unconfirmed.")
    missing, added = original - built, built - original
    differ, capitals = written_differently(forms_a, forms_b)
    print(f"original: {sum(original.values())} words   rebuilt: {sum(built.values())} words")
    if not original or not built:
        print("\nNOTHING WAS COMPARED: " + (" and ".join(n for n, c in (("the original", original), ("the rebuilt CV", built)) if not c))
              + " has no text to read (a scan, or text drawn as shapes). Read the pages as images.")
        sys.exit(2)
    if footer:
        shown = list(dict.fromkeys(footer))
        print("Not compared, taken for the rebuilt CV's page footer: " + "; ".join(shown[:6]) + (" ..." if len(shown) > 6 else "")
              + ". If one of these is a line of the CV itself and not its footer (a CV with `page-numbers` or `footer-name` off can hold such a line), compare it by eye.")
    if strangers:
        print(f"\nThe rebuilt CV's footer and the PDF's title (\"{title}\") hold words the original does not: {', '.join(strangers)}. "
              "They come from `cv.with(name: ..., kind: ...)` at the top of cv.typ: type the owner's name there, and for `kind` the word the original uses for itself, or \"\".")
    if running:
        shown = collections.Counter(running)
        print("Not compared, taken for the original's own running header or footer (a line at the top or bottom of three pages or more; # is a figure): "
              + "; ".join(f"{x} x{n}" for x, n in shown.most_common(8)) + (" ..." if len(shown) > 8 else "") + ". If one is a line of the CV, compare it by eye.")
    if icons:
        print("Not compared, drawn in an icon font in the original (pictures that the text layer gives as characters): "
              + "  ".join(x + (f" x{n}" if n > 1 else "") for x, n in sorted(icons.items())[:20]) + ". Look at the page for what each one shows.")
    if back_a or back_b or open_a or open_b:
        print(f"Hyphens ending a line, which pdftotext drops: {back_a} put back in the original and {back_b} in the rebuilt CV, where "
              + ("cv.typ" if source else "the other file") + " writes the word with its hyphen.")
        for name, left in (("original", open_a), ("rebuilt CV", open_b)):
            if left:
                print(f"    Not decided in the {name} ({len(left)}), read here as one word; the hyphen may be real. Read each on the page: " + "  ".join(left[:30]) + (" ..." if len(left) > 30 else ""))
    report("In the original, missing from the rebuilt CV", missing)
    report("Only in the rebuilt CV", added)
    if differ:
        print(f"\nSame word, another sign or figure: {len(differ)}. Each changes what the CV says "
              "(\"~30%\" is not \"30%\", \"1-2\" is not \"12\"); in cv.typ write \\~ \\$ \\# \\<.")
        for a, b in differ:
            print(f"    original: {a}    rebuilt: {b}")
    if capitals:
        print(f"\nSame word, other capitals: {len(capitals)} (expected for headings the style sets in capitals; "
              "a name must keep the original's).")
        for a, b in capitals:
            print(f"    original: {a}    rebuilt: {b}")
    if counts:
        print(f"\nSigns counted in the whole text that differ: {len(counts)}. A sign can be lost where no word shows it "
              "(\"~$2M\", \"2019~2021\", \"A*\", \"<$5\"): find each one in the original.")
        for c, a, b in counts:
            print(f"    {c}   original: {a}    rebuilt: {b}")
    only_a, only_b, pieces = figures_differ(text_a, text_b)
    print(f"\nWords with a figure, compared exactly as written: {sum(1 for w in page_words(text_a) if has_digit(w[0]))} in the original, {sum(1 for w in page_words(text_b) if has_digit(w[0]))} in the rebuilt CV.")
    if only_a or only_b:
        show = lambda d: "  ".join(w + (f" x{n}" if n > 1 else "") for w, n in sorted(d.items())[:80]) + (" ..." if len(d) > 80 else "")
        print(f"    in the original only ({sum(only_a.values())}): {show(only_a) or 'none'}\n    in the rebuilt CV only ({sum(only_b.values())}): {show(only_b) or 'none'}")
        print("    Each is a figure the other file writes differently or does not have: a sign, a unit, a separator, a digit. "
              "Expected: a numbered list's own figures, a link printed in full. Explain every other one, or fix cv.typ.")
    else:
        print("    the same in both")
    if pieces:
        print(f"    In pieces in one file and whole in the other ({len(pieces)}): a line's end, or a space gained or lost inside a figure (\"1 200\" and \"1200\"): "
              + "; ".join(f"\"{p}\" / \"{w}\"" for p, w in pieces[:12]) + (" ..." if len(pieces) > 12 else ""))
    quotes = quotes_differ(text_a, text_b)
    if quotes:
        print(f"\nQuote marks, apostrophes and ellipses drawn differently on the two pages: {len(quotes)}. Typst turns a typed \" or ' into the language's marks "
              "and three dots into an ellipsis; to print the original's own, type that character itself, or \\\", \\' and .\\.. for the plain ones.")
        for c, a, b in quotes:
            print(f"    {c}   original: {a}    rebuilt: {b}")
    typed = report_characters(text_a, typed_text, kind) if source else False
    print(SCOPE.format(source="; the characters of the original against cv.typ as typed" if source else " (give --source cv.typ to compare the original's characters with cv.typ as typed as well)"))
    if not missing and not added and not differ and not counts and not only_a and not only_b and not typed and not strangers:
        print("\nSame words in both" + (f", apart from the {len(open_a) + len(open_b)} place(s) listed above where a hyphen at a line's end is not decided: read each on the page." if open_a or open_b else ".")
              + (" Capitals differ, see above." if capitals else ""))
    else:
        print("\nExpected differences: an address printed in full where the original showed a label, and a footer "
              "that is not listed above as taken out (the name alone, without \"— CV\"). Explain every other line, or fix cv.typ.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a CV's letters, whatever this computer's own encoding is
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
