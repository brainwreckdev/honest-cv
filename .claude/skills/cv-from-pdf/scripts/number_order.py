#!/usr/bin/env python3
"""Do pairs of numbers stand the same way round in the rebuilt CV as in the original?

    number_order.py original.pdf build/cv.pdf

In right-to-left text a range such as "2019 – 2021" can print with either year on the left,
and neither the extracted text nor a small page image shows reliably which. This script
reads where each word stands on the page (pdftotext -bbox-layout) and lists every pair of
neighbouring numbers that the two files print in opposite orders. It reads positions, not
text order, so it works for any language; it is meant for right-to-left CVs.

Two numbers are a pair when they stand side by side on a line, with a dash or a joining
word between them, or with one other word alone between them ("2019 bis 2021"); a number
keeps its unit ("5ns", "5MB/s"). Numbers further apart, or on two lines, are not compared.
A pair is called turned round only when the other file prints the same two numbers the other way:
two complete dates exchanged ("1 Jan 2020 – 2 Jan 2020" as "2 Jan 2020 – 1 Jan 2020") change
"2020 – 2" into "2020 – 1", which is not that, and pass. Read ranges of complete dates on the page.
A range written without spaces ("2015-2019") is one word to the PDF; such words are compared
as they are extracted, which both files go through alike.
Exit status: 0 when no pair is reversed; 1 when one is, or when a pair must be read on the page
("CHECK ON THE PAGE"); 2 when a file cannot be read or holds nothing this can pair.
"""
import collections
import html
import re
import subprocess
import sys
import unicodedata

JOINERS = {"-", "–", "—", "‐", "‑", "‒", "−", "/", "|", "to", "until", "־", "עד", "דע", "ועד", "דעו", "до", "по", "إلى", "ىلإ", "الى", "ىلا", "حتى", "ىتح"}  # pdftotext gives Hebrew words in the order they are drawn: "דע" is "עד"
MARKS = dict.fromkeys(map(ord, "‎‏‪‫‬‭‮⁦⁧⁨⁩"))
DASHES = {"-", "–", "—", "‐", "‑", "‒", "−", "־"}
BROKEN = {}  # per file: the number beside each dash that ends or begins a right-to-left line


def pointed(word, core):
    """`core` (the word with signs taken off) with the decimal point the word has before its
    first figure, if taking the signs off lost it: ".5", "$.5" and "−.5" are not "5"."""
    a, b = re.search(r"\d", word), re.search(r"\d", core)
    if a and b and word[max(a.start() - 1, 0):a.start()] == "." and core[max(b.start() - 1, 0):b.start()] != ".":
        return core[:b.start()] + "." + core[b.start():]
    return core


def plain(word):
    """One spelling for what text tools give in several: "½" and "1⁄2", "10’000" and "10'000", "1e−3" and "1e-3"."""
    word = re.sub(r"(?<=\d)(?=[\u00bc-\u00be\u2150-\u215e])", "&", word)  # "1½" is one and a half, "1&1/2": one number, and not "11/2"
    word = "".join(unicodedata.normalize("NFKC", c) if "VULGAR FRACTION" in unicodedata.name(c, "") else c for c in word)
    word = re.sub(r"(?<=\d)[\u2019\u2032](?=\d)", "'", word.replace("\u2044", "/"))
    return re.sub(r"(?<=\d[eE])\u2212(?=\d)", "-", word)


def number(word):
    """The figures of a word that is a number with at most some punctuation around it."""
    word = plain(word)
    core = word.strip("()[]{},.;:·•|\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb+-–—‐‑‒−־%\u066a‰‱°′″±~<>=≤≥≈")  # "2021-", "+972", "10%": a number with a sign attached
    core = re.sub(r"^[A-Za-z]{1,3}(?=[$\u00a2-\u00a5\u20a0-\u20c0])", "", core)  # "US$5", "A$5", "HK$5", "R$5": the letters are the currency's
    core = "".join(c for c in core if unicodedata.category(c) != "Sc")  # "$5", "₪10"
    core = pointed(word, core)
    # As written, not in small letters: "5MB" (megabytes) is not "5Mb" (megabits).
    # "1,200" with its comma; with its unit, so "5k" is not "5m", nor "5ms" "5s": "5ns", "5°c", "5mb/s", "5μs"
    return core if re.fullmatch(r"\.?\d(?:[\d.,/:&\u066b\u066c]|['\u2019\u2032](?=\d))*(?:[eE][+\u2212-]?\d+)?(?:°?[^\W\d_\u0590-\u08ff\ufb1d-\ufefc]{1,15}\d?(?:/[^\W\d_\u0590-\u08ff\ufb1d-\ufefc]{1,4}\d?)?)?", core) else None


def marked(word):
    """A number with its sign and unit, for two that differ in nothing else: "−5" and "+5"."""
    word = plain(word)
    word = pointed(word, word.strip("()[]{},.;:·•|\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb–—‐‑‒־")).replace("-", "−")
    # a joiner glued to it ("−5–") is not part of it
    # One order for what a figure carries, wherever the page puts each piece: Arabic text gives
    # the percent sign before its figure, a currency sign after it, a sign at either end
    # ("٪٥−", "5€+"). Sign, currency, figure, percent.
    money = "".join(c for c in word if unicodedata.category(c) == "Sc")
    percent = "".join(re.findall("[%\u066a]", word))
    body = "".join(c for c in word if unicodedata.category(c) != "Sc" and c not in "%\u066a")
    if (money or percent) and re.fullmatch(r"[+−±]?\.?\d[\d.,]*[^\W\d_]{0,3}[+−±]?", body):
        if body[:1] in "+−±":
            return body[0] + money + body[1:].rstrip("−") + percent
        if body[-1:] in "+−±":
            return body[-1] + money + body[:-1] + percent
        return money + body + percent
    if word[:1] in "+−±":
        return word.rstrip("−")  # "−5−": its own sign in front, a joiner after
    # Right-to-left text prints a sign after its number ("5+"): the same number as "+5".
    return word[-1] + word[:-1] if word[-1:] in "+−±" and (word[:1].isdigit() or word[:1] == ".") else word


SPAN = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')


def rows(out):
    """The words of each visible line, left to right -> lists of (x, word).

    pdftotext's own lines split where the spacing is wide ("2021   –   2019" becomes three),
    so words are put together again by where they stand: the same baseline on the same page,
    with no gap wider than 20pt between neighbours (wider than any word space,
    narrower than the space between a heading and its date).
    """
    for page in out.split("<page ")[1:]:
        # Words stand on one line when their boxes share most of their height: the tops and
        # the middles differ with the font and the size ("2021" set larger than "2019"), but a
        # word of the next line shares almost nothing.
        found = sorted(((float(y) + float(y2)) / 2, float(y), float(y2), float(x), float(x2), html.unescape(w).translate(MARKS)) for x, y, x2, y2, w in SPAN.findall(page))
        lines, top, bottom = [], None, None
        for _, y, y2, x, x2, w in found:
            if top is None or min(y2, bottom) - max(y, top) < 0.5 * min(y2 - y, bottom - top):
                lines.append([])
            lines[-1].append((x, x2, w.strip(), w != w.strip()))  # a word given with spaces round it does not touch its neighbours
            top, bottom = y, y2
        for line in lines:
            row, last_x2 = [], 0.0
            line.sort()
            # A sign that right-to-left text sets apart from its number ("5", "+" as two boxes
            # touching each other) is put back on it; a sign with spaces round it stays a word.
            i = 0
            while i < len(line):
                x, x2, w, spaced = line[i]
                if w in ("%", "\u066a") and not spaced:  # Arabic's percent sign comes as a box of its own before its figure: put after it, as read
                    if i + 1 < len(line) and line[i + 1][0] - x2 < 0.6 and number(line[i + 1][2]) is not None:
                        line[i:i + 2] = [(x, line[i + 1][1], line[i + 1][2] + w, False)]
                        continue
                    if i and x - line[i - 1][1] < 0.6 and number(line[i - 1][2]) is not None:
                        line[i - 1:i + 1] = [(line[i - 1][0], x2, line[i - 1][2] + w, False)]
                        continue
                # A currency sign, alone or with the number's sign, set apart from its figure the same way ("5", "$−"): in front of it, as read.
                if w and not spaced and all(unicodedata.category(c) == "Sc" or c in "+-−±" for c in w) and any(unicodedata.category(c) == "Sc" for c in w):
                    for j, near in ((i - 1, i and x - line[i - 1][1] < 0.6), (i + 1, i + 1 < len(line) and line[i + 1][0] - x2 < 0.6)):
                        if near and number(line[j][2]) is not None:
                            sign = "".join(c for c in w if c in "+-−±")
                            a, b = min(i, j), max(i, j)
                            line[a:b + 1] = [(line[a][0], line[b][1], sign + "".join(c for c in w if c not in "+-−±") + line[j][2], False)]
                            break
                    else:
                        i += 1
                    continue
                if w in ("+", "-", "−", "±") and not spaced:
                    if i and x - line[i - 1][1] < 0.6 and number(line[i - 1][2]) is not None:
                        line[i - 1:i + 1] = [(line[i - 1][0], x2, w + line[i - 1][2], False)]  # in front, where it is read: at the end it would pass for a joiner
                        continue
                    if i + 1 < len(line) and line[i + 1][0] - x2 < 0.6 and number(line[i + 1][2]) is not None:
                        line[i:i + 2] = [(x, line[i + 1][1], w + line[i + 1][2], False)]
                        continue
                i += 1
            for x, x2, w, _ in line:
                if row and x - last_x2 > 20:
                    yield row
                    row = []
                # "(0)50" is two numbers: a bracket inside a word divides it.
                row.extend((x + i * 0.01, part) for i, part in enumerate(p for p in re.split(r"[()\[\]\s]", w) if p))
                last_x2 = x2
            if row:
                yield row


def scan(words):
    """The pairs of one line's words: (sure, joined, loose) counters."""
    found, joined, loose = collections.Counter(), collections.Counter(), collections.Counter()
    # A pair is two numbers with nothing between them ("972 50"), with a joiner and at
    # most one other word on each side of it ("Jan 2019 – Dec 2021"),
    last, last_marked, last_unit, between, joiner = None, None, "", 0, False
    words = list(words)
    for at, (_, word) in enumerate(words):
        n = number(word)
        # A unit written apart from its figure ("5 ms – 5 s") tells two equal figures apart.
        unit = words[at + 1][1].rstrip(".,;:!?)\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb") if at + 1 < len(words) else ""
        unit = " " + unit if re.fullmatch(r"[A-Za-zµμ°]{1,4}[0-9²³]?(?:/[A-Za-zµμ°]{1,4}[0-9²³]?)?", unit) and unit.casefold() not in JOINERS else ""
        dashes = "-–—‐‑‒−־"
        if n is not None:
            glued = word.strip("()[]{},.;:·•|\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb+")  # "2019–" and "–2021" carry their joiner
            # ... or with one word alone between them: a joiner in a language this script has
            # no list for ("2019 bis 2021", "2019 إلى 2021").
            # Kept apart from the others, so that they are compared only with their like.
            # A hyphen or minus in front of a number that follows a word is its sign ("bis −5"), not a joiner.
            sure = between == 0 or ((joiner or (glued[:1] in dashes and glued[:1] not in "-−")) and between <= 2)
            if last is not None and (sure or between == 1):
                a, b = (last, n) if last != n else (last_marked, marked(word))  # "5 – 5" says nothing, "−5 – +5" does
                if a == b:
                    a, b = a + last_unit, b + unit  # ... and "5 ms – 5 s"; only then, or the one unit of "−5 – +5 dB" would make two other numbers of them
                if a != b:
                    (found if sure else loose)[(a, b)] += 1
            last, last_marked, last_unit, between, joiner = n, marked(word), unit, 0, glued[-1:] in dashes
        elif word.casefold() in JOINERS:
            joiner = True
        elif not re.search(r"\w", word):
            continue  # a bracket or a sign standing alone: "+972 (50) 1234567"
        else:
            between += 1
            if word[:1] in dashes or word[-1:] in dashes:
                joiner = True  # "–Dec": a dash glued to a month's name
            # "2015-2019", "$5–$10", "1,200–3,400": numbers joined by dashes into one word.
            # Divided at a dash that follows a figure or a unit; a sign after it stays with what follows ("−5–+5").
            raw = re.split("(?<=[^\\s" + re.escape(dashes) + "])(?:(?<!\\d[eE])[-−]|[–—‐‑‒־])",  # not the minus of an exponent ("1e-3–1e-6")
                           pointed(word, word.strip("()[]{},.;:·•|\"'\u201c\u201d\u2018\u2019\u201e\u00ab\u00bb")).rstrip(dashes))
            parts = [number(x) for x in raw]
            if len(parts) > 1 and None not in parts:
                # "+972 50-123-4567": a joined run is also one neighbour of the numbers beside it.
                whole = "-".join(parts)
                # Paired with the number before it as a plain number is: next to it, across a
                # joiner, or (apart from the others) across one word alone ("2019-03 bis 2021-06").
                gap = between - 1
                if last is not None and (gap == 0 or (joiner and gap <= 2)):
                    found[(last, whole)] += 1
                elif last is not None and gap == 1:
                    loose[(last, whole)] += 1
                for (a, b), (ma, mb) in zip(zip(parts, parts[1:]), zip(map(marked, raw), map(marked, raw[1:]))):
                    if a == b:
                        a, b = ma, mb  # "−5–+5", "$5–€5"
                    if a != b:
                        joined[(a, b)] += 1
                last, last_marked, between, joiner = whole, whole, 0, False
    return found, joined, loose


def pairs(path):
    """Counter of (left number, right number) for neighbours on one line, and joined ranges."""
    try:
        out = subprocess.run(["pdftotext", "-bbox-layout", path, "-"], capture_output=True, text=True, encoding="utf-8", check=True).stdout
        # One spelling for a figure whatever digits it is written in (full-width, Arabic-Indic):
        # a range typed in other digits and turned round is still that range turned round.
        out = "".join(str(unicodedata.digit(c)) if c.isdigit() and not c.isascii() and unicodedata.category(c) == "Nd" else c for c in out)
        out = out.replace("\u066b", ".").replace("\u066c", ",")  # Arabic's decimal point and thousands mark, read as "." and ","
    except FileNotFoundError:
        print("number_order: pdftotext is not installed (it comes with poppler)", file=sys.stderr)
        sys.exit(2)
    except subprocess.CalledProcessError as e:
        print(f"number_order: cannot read {path}: {e.stderr.strip()}", file=sys.stderr)
        sys.exit(2)
    totals = [collections.Counter(), collections.Counter(), collections.Counter()]
    BROKEN[path] = []
    for words in rows(out):
        # A range broken over two lines in a right-to-left line: a dash at the line's edge beside
        # a number. Its two ends are on different lines and are not compared, so it is named.
        byx = sorted(words)
        if len(byx) > 1 and any(re.search("[\u0590-\u08ff\ufb1d-\ufefc]", w) for _, w in byx):
            for edge, beside in ((byx[0][1], byx[1][1]), (byx[-1][1], byx[-2][1])):
                if edge.translate(MARKS) in DASHES and re.search(r"\d", beside):
                    BROKEN[path].append(beside.translate(MARKS))
        # "10 000", "1 000 000 €": thousands grouped by spaces are one number, or the halves
        # of a reversed range would pair with each other and hide it. Read both ways, since
        # "612 345" in a telephone number is two groups whose order matters: a pair found in
        # either reading counts once.
        grouped = []
        for x, word in [(x + i * 0.001, part) for x, w in words  # "10 000–20 000": the dash glued between two groups is set apart first
                        for i, part in enumerate(p for p in (re.split(r"(?<=[^\s\-–—‐‑‒−־])(?<!\d[eE])([-–—‐‑‒−־])(?=\S)", w) if re.search(r"\d", w) else [w]) if p)]:
            if grouped and re.fullmatch(r"\D{0,3}\d{1,3}(?: \d{3})*", grouped[-1][1]) and re.fullmatch(r"\d{3}(?:[.,]\d+)?\D{0,11}", word):
                grouped[-1] = (grouped[-1][0], grouped[-1][1] + " " + word)
            else:
                grouped.append((x, word))
        readings = [scan(words)]
        if any(" " in w for _, w in grouped):
            readings.append(scan([(x, w.replace(" ", "")) for x, w in grouped]))
        for i in range(3):
            line = collections.Counter()
            for r in readings:
                line |= r[i]
            totals[i] += line
    return tuple(totals)


def reversed_pairs(original, built):
    """Pairs the built file prints one way more often, and the original the other way."""
    out = []
    for (a, b), n in sorted(built.items()):
        extra = n - original.get((a, b), 0)
        missing = original.get((b, a), 0) - built.get((b, a), 0)
        if extra > 0 and missing > 0:
            out.append((a, b, min(extra, missing)))
    return out


def main(argv):
    if len(argv) != 3 or argv[1].startswith("-"):
        print(__doc__.strip())
        return 0 if len(argv) > 1 and argv[1] in ("-h", "--help") else 2
    (orig, orig_joined, orig_loose), (built, built_joined, built_loose) = pairs(argv[1]), pairs(argv[2])
    spaced, single = reversed_pairs(orig, built) + reversed_pairs(orig_loose, built_loose), reversed_pairs(orig_joined, built_joined)
    # The two files may pair one range in different groups ("2019 bis 2021" plain in one and
    # with a dash in the other): both groups together, less what is already listed.
    # One line for each pair, with the larger count: a pair may stand in both groups.
    most = {}
    for a, b, n in spaced + reversed_pairs(orig + orig_loose, built + built_loose):
        most[(a, b)] = max(n, most.get((a, b), 0))
    spaced = [(a, b, n) for (a, b), n in sorted(most.items())]
    for a, b, n in spaced:
        times = "" if n == 1 else f" ({n} times)"
        print(f'REVERSED: the original prints "{b} … {a}" (with {b} on the left), the rebuilt CV prints "{a} … {b}"{times}')
    for a, b, n in single:
        times = "" if n == 1 else f" ({n} times)"
        print(f'REVERSED, read from the text: the original gives "{b}-{a}", the rebuilt CV "{a}-{b}"{times}; compare the two on the page')
    # One file writes a range with spaces and the other without: positions say how one prints
    # and only the text how the other does, so this is a line to look at, not a verdict.
    # Only what the two files do not have alike: a CV with "1 – 2" and, elsewhere, "2-1" is not a case.
    mixed = reversed_pairs(orig_joined - built_joined, built - orig) + reversed_pairs(orig - built, built_joined - orig_joined)
    # ... and the same against the pairs with one word between them, apart from the others,
    # which they would cancel ("$10 and −5" beside "$5 – $10").
    seen = {x[:2] for x in mixed}
    mixed += [x for x in reversed_pairs(orig_joined - built_joined, built_loose - orig_loose) + reversed_pairs(orig_loose - built_loose, built_joined - orig_joined) if x[:2] not in seen]
    for a, b, n in mixed:
        print(f'CHECK ON THE PAGE: "{b}" and "{a}" are written with spaces in one file and as one word in the other, '
              f'and may stand the other way round; the rebuilt CV gives "{a} … {b}"')
    # Two equal figures told apart by units written after a space ("5 GB – 5 TB"): without
    # #keep-order a right-to-left line prints the pieces in another order, and the pair is
    # then not found turned round but simply gone.
    was, now = orig + orig_loose, built + built_loose
    gone = [(a, b) for (a, b), n in sorted(was.items()) if " " in a and " " in b and a.split(" ")[0] == b.split(" ")[0] and now[(a, b)] < n]
    for a, b in gone:
        print(f'CHECK ON THE PAGE: the original has "{a} … {b}" on one line; the rebuilt CV does not print these two in that order')
    broken = BROKEN.get(argv[2], [])
    for word in broken:
        print(f'CHECK ON THE PAGE: in the rebuilt CV a range is broken over two lines at "{word}", so its two ends were not compared. '
              "Read it on the page against the original, or keep it on one line: #box[#keep-order[2019 – 2021]].")
    if spaced or single or mixed or gone or broken:
        print("In a right-to-left CV, wrap a range that must keep its written order: #keep-order[2019 – 2021]; "
              "to turn one round, write its numbers in the other order. Then build and run this again.")
        return 1
    total = sum(orig.values()) + sum(orig_joined.values()) + sum(orig_loose.values())
    for path in argv[1:3]:
        if not subprocess.run(["pdftotext", path, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip():
            print(f"number_order: {path} has no text to read (a scan, or text drawn as shapes). NOTHING WAS COMPARED: "
                  "check every range and pair of numbers on the page images.")
            return 2
    if not total:
        print("number_order: NOTHING WAS COMPARED. The original has no two numbers this can pair (on one line, with a dash, a slash, \"to\" or at most one word between them). "
              "Its ranges may be broken over lines, set in table cells, or drawn in a way the text layer splits: read every range and pair of numbers on the page images.")
        return 2
    print(f"number_order: no pair of numbers is printed the other way round ({total} pairs in the original).")
    print("Compared: two numbers standing on one line with a dash, a slash, \"to\" or at most one word between them. "
          "Not compared: numbers further apart or on two lines; two complete dates exchanged inside one range; which job a range belongs to. Read those on the page.")
    return 0


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a CV's letters, whatever this computer's own encoding is
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv))
