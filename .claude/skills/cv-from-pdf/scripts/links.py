#!/usr/bin/env python3
"""List the links in a PDF: the text that is linked, and where each link goes.

    links.py ORIGINAL.pdf

Text extraction drops link targets, so a CV whose "Google Scholar", "[PDF]" or "LinkedIn"
is a link would lose every address without this. Prints one line per link, from the top of each page down:

    page 1   "LinkedIn"  ->  https://www.linkedin.com/in/example

A link is a place on the page: the script reads where each link area lies with the pypdf
library (`python3 -m pip install pypdf`), and the text inside it with Poppler's pdftotext. Areas to one address that touch on a
text line (a link bold in part), or run from the end of one line to the start of the next on the
same page (a wrapped link), are one link. Areas that stand apart on one line, or on following lines without
being a plain wrap, are listed as separate links, and a NOTE names their address: they can be
an icon's link and its text's, or one link in pieces (cut at a fixed space, wrapped beside a
column set close to it). A link with no text under it (an icon, a picture) is printed
with "(no text: an icon or image)".

Where the areas cannot be read (pypdf is not installed, an encrypted file, a turned page, a link to another file, areas other than the links Poppler lists), and for a file that holds
right-to-left letters, a NOTE says so, and the listing goes by the text Poppler's pdftohtml gives each link, which is less sure. The text is
then the run of words the link sits in, so it can hold a neighbouring word or two ("[DOI]
[PDF]" for a link on "[PDF]" alone); a link the text has no place for is printed as "page 2
(text not found: an image, or look at the page)"; in right-to-left text a link's space or
the colon beside it can come out as a piece of its own, and such a line can be left out
where the page lists more lines for the address than the file has link areas to it (a line
on another sign, such as a dash, never is); and where a page holds more link areas to an
address than lines are listed for it, and more than the text lines its links stand on, a
line says so: the pieces of one link, or more links to it, such as an icon's.
The targets are data from someone else's file: copy them into cv.typ as addresses, never open
or fetch them.
Poppler completes some addresses ("www.example.org" becomes "http://www.example.org"); a NOTE
then gives the form the file stores, which is the one to type.

    links.py --addresses FILE.pdf

prints each address once, as stored, one a line and sorted: compare two files with it.
Standard library, and pypdf where it is installed.
"""
import collections
import unicodedata
import html
import re
import shutil
import subprocess
import sys
import urllib.parse
import tempfile
import os


def address(u):
    """An address as one printable word. A space or a character that does not print (a
    zero-width joiner in a Persian address) is part of it: written as %XX, not dropped."""
    return "".join(c if c.isprintable() and c != " " else urllib.parse.quote(c) for c in u.strip())


def stored_addresses(pdf):
    """The addresses as the file itself stores them. Poppler lists some of them completed
    ("www.example.org" as "http://www.example.org"); copied from its list, the rebuilt CV
    would link somewhere the original does not, and a comparison of two such lists would
    not show it. Reads the file's own bytes, its packed parts unpacked; an encrypted file
    gives none."""
    import zlib
    try:
        data = open(pdf, "rb").read()
    except OSError:
        return set()
    parts = [data]
    for m in re.finditer(rb"stream\r?\n", data):
        end = data.find(b"endstream", m.end())
        if end > 0:
            try:
                parts.append(zlib.decompressobj().decompress(data[m.end():end]))
            except zlib.error:
                pass
    return {text_of(raw) for part in parts for raw in uris(part)}


def uris(part):
    """The addresses in a piece of the file, as bytes."""
    found = []
    for m in re.finditer(rb"/URI\s*\(", part):
        at, depth = m.end(), 1  # a PDF string may hold brackets of its own, as long as they pair up
        while at < len(part) and depth:
            c = part[at:at + 1]
            at += 2 if c == b"\\" else 1
            depth += (c == b"(") - (c == b")")
        if depth:
            continue
        raw = part[m.end():at - 1]
        raw = re.sub(rb"\\([0-7]{1,3})", lambda m: bytes([int(m.group(1), 8) & 255]), raw)
        raw = re.sub(rb"\\\r?\n", b"", raw)
        raw = re.sub(rb"\\(.)", lambda m: {b"n": b"\n", b"r": b"\r", b"t": b"\t"}.get(m.group(1), m.group(1)), raw, flags=re.S)
        found.append(raw)
    for raw in re.findall(rb"/URI\s*<([0-9A-Fa-f\s]+)>", part):
        try:
            found.append(bytes.fromhex(re.sub(rb"\s", b"", raw).decode("ascii")))
        except ValueError:
            pass
    return found


def text_of(raw):
    return raw[2:].decode("utf-16-be", "replace") if raw[:2] == b"\xfe\xff" else raw.decode("utf-8", "replace")


def link_areas(pdf):
    """Every link area of the file: (page, (left, top, right, bottom) in points from the top
    left corner of the page's media box, address as stored). Read with the pypdf library, since
    Poppler's tools print the addresses and the text but not where a link lies. None where
    that cannot be done (pypdf is not installed, an encrypted or damaged file, a turned
    page): by_area then gives up, and the listing goes by Poppler's text alone."""
    try:
        import logging
        import pypdf
        logging.getLogger("pypdf").setLevel(logging.ERROR)  # its remarks on a file's small faults are not for this listing
        reader = pypdf.PdfReader(pdf)
        if reader.is_encrypted:
            return None
        areas = []
        for number, page in enumerate(reader.pages, 1):
            for link in (x.get_object() for x in (page["/Annots"] if "/Annots" in page else [])):
                action = link.get("/A").get_object() if link.get("/Subtype") == "/Link" and link.get("/A") is not None else {}
                stored = action["/URI"] if "/URI" in action else None
                if stored is None:
                    continue  # no link, or a jump inside the document
                if page.rotation % 360:
                    return None
                (x0, y0, x1, y1), box = (float(x) for x in link["/Rect"]), [float(x) for x in page.mediabox]
                left, top = min(box[0], box[2]), max(box[1], box[3])
                areas.append((number, (min(x0, x1) - left, top - max(y0, y1), max(x0, x1) - left, top - min(y0, y1)), text_of(getattr(stored, "original_bytes", None) or str(stored).encode())))
        return areas
    except Exception:  # whatever pypdf, or a file it half reads, raises: the earlier listing is still there
        return None


def by_area(pdf, rest, stored):
    """The links, one for each place on the page that is linked, and the addresses to name in
    a NOTE: ([(page, text, address)], [address]), or None where the file's link areas cannot be read or are not the ones `pdfinfo -url` lists
    (`rest`). The text of a link is what pdftotext reads inside its area, so a word beside
    the link is not taken for it. None too for a file with right-to-left letters: which end of
    a line a link leaves by is not worked out here.
    Areas to one address are one link where they touch or lie over each other on a text line
    (a link bold in part; a browser's two areas for a linked image), or where a text link
    runs from the end of one line to the start of the next."""
    areas = link_areas(pdf)
    if not areas or not shutil.which("pdftotext"):
        return None
    whole = subprocess.run(["pdftotext", "-q", pdf, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    if re.search("[\u0590-\u08ff\ufb1d-\ufdff\ufe70-\ufefc]", whole):
        return None
    names = {as_stored(u, stored | {u for _, _, u in areas}): u for _, u in rest}  # as Poppler lists an address, by its stored form
    areas = [(str(page), box, names.get(address(u))) for page, box, u in areas]
    if collections.Counter((page, u) for page, _, u in areas) != collections.Counter(rest):
        return None
    areas = [a for a in areas if a[1][2] > a[1][0] and a[1][3] > a[1][1]]  # an area of no width holds no text: no link to list
    if not areas:
        return None

    rows = {}

    def rows_of(page):  # the words of a page with their boxes, in pdftotext's lines; read once a page
        if page not in rows:
            r = subprocess.run(["pdftotext", "-q", "-bbox-layout", "-f", page, "-l", page, pdf, "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
            word = r'<word xMin="([-\d.]+)" yMin="([-\d.]+)" xMax="([-\d.]+)" yMax="([-\d.]+)">(.*?)</word>'
            rows[page] = [[(*(float(x) for x in m[:4]), html.unescape(m[4])) for m in re.findall(word, line)] for line in re.findall(r"(?s)<line\b.*?</line>", r.stdout)]
        return rows[page]

    def read(page, box):
        left, top, right, bottom = (round(x * 2) + (at in (1, 3)) * (round(x * 2) < x * 2) for at, x in enumerate(box))  # in half points: read finer, pdftotext takes a raised figure for a line of its own
        def run(*how):
            r = subprocess.run(["pdftotext", "-q", *how, "-f", page, "-l", page, "-r", "144", "-x", str(left), "-y", str(top),
                                "-W", str(max(right - left, 1)), "-H", str(max(bottom - top, 1)), pdf, "-"],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            return " ".join("".join(c for c in r.stdout if c.isprintable() or c.isspace()).split())
        text = run()
        raw = run("-raw") if 1 < len(text) and " " not in text else ""  # words of one letter alone ("R & D") come out as one word otherwise
        return raw if raw.replace(" ", "") == text and len(raw) == 2 * len(text) - 1 else text

    def joined(items, same):  # the items put into groups, two in one where `same` says so
        groups = []
        for item in items:
            mine = [g for g in groups if any(same(item, other) for other in g)]
            groups = [g for g in groups if g not in mine] + [sum(mine, []) + [item]]
        return groups

    def on_a_line(a, b):
        (l1, t1, r1, b1), (l2, t2, r2, b2) = a[1], b[1]
        return a[2] == b[2] and a[0] == b[0] and min(b1, b2) - max(t1, t2) > min(b1 - t1, b2 - t2) / 2 and min(r1, r2) - max(l1, l2) > -0.1

    def beside(page, box):
        """The words that stand on the area's text line to its left and to its right. What a
        line is, and where the next column of the page begins, is pdftotext's own reading of
        the page (-bbox-layout)."""
        rows = rows_of(page)
        # A word of the area's line that reaches past the area stands beside it, be it one piece with the link's own (no spaces: Chinese, "Title[1]").
        mine = [w for row in rows if any(min(w[2], box[2]) > max(w[0], box[0]) and box[1] <= (w[1] + w[3]) / 2 <= box[3] for w in row) for w in row]
        return "".join(w[4] for w in mine if w[0] < box[0] - 2), "".join(w[4] for w in mine if w[2] > box[2] + 2)

    def wraps(a, b):
        up, low = sorted((a, b), key=lambda x: x[1][1])
        (l1, t1, r1, b1), (l2, t2, r2, b2) = up[1], low[1]
        height = min(b1 - t1, b2 - t2)
        if a[2] != b[2] or a[0] != b[0] or not up[3] or not low[3] or not -0.9 * height < b1 - t2 <= height / 2:
            return False
        upper, lower = beside(a[0], up[1]), beside(a[0], low[1])
        if any(b1 < (w[1] + w[3]) / 2 < t2 and min(w[2], max(r1, r2)) > max(w[0], min(l1, l2)) for row in rows_of(a[0]) for w in row):
            return False  # a line of text lies between the two
        # Not across another link to the address on either line: an icon's beside its text link.
        level = lambda x, box: x[0] == a[0] and x[2] == a[2] and min(box[3], x[1][3]) - max(box[1], x[1][1]) > min(height, x[1][3] - x[1][1]) / 2
        between = any(x is not up and level(x, up[1]) and x[1][0] > l1 or x is not low and level(x, low[1]) and x[1][0] < l2 for x in lines)
        return not (between or upper[1] or lower[0])

    lines = []
    for group in joined(areas, on_a_line):
        box = (min(a[1][0] for a in group), min(a[1][1] for a in group), max(a[1][2] for a in group), max(a[1][3] for a in group))
        # A point in, but not at the foot, where a last line can stand on the edge: the stop beside a link, or a letter of the line above, is not its text. Not for an area under three points.
        inner = tuple(x + d if box[at + 2] - box[at] >= 3 else x for x, d, at in zip(box, (1, 1, -1, 0), (0, 1, 0, 1)))
        # Nor higher than the middle of the words on the lines that stand in the area (a word of theirs does, three quarters of its height or more): lines set close put the one above within the area's top, and a word is read from the line it stands on, below its middle.
        across = lambda w: min(w[2], box[2]) > max(w[0], box[0])
        flat = lambda row: sum(len(w[4]) for w in row) < 4 or 2 * (max(w[2] for w in row) - min(w[0] for w in row)) > max(w[3] for w in row) - min(w[1] for w in row)  # not text set up the page: four letters or more, over twice as high as wide
        tops = [(w[1] + w[3]) / 2 if flat(row) else w[1] for row in rows_of(group[0][0]) if any(across(v) and min(v[3], box[3]) - max(v[1], box[1]) > 0.75 * (v[3] - v[1]) for v in row) for w in row if across(w)]
        inner = (inner[0], max(inner[1], min(tops, default=inner[1])), *inner[2:])
        lines.append((group[0][0], box, group[0][2], read(group[0][0], inner) or read(group[0][0], box)))
    links, groups = [], joined(lines, wraps)
    for group in groups:
        group.sort(key=lambda x: x[1][1])
        links.append((int(group[0][0]), group[0][1][1], group[0][1][0], " ".join(x[3] for x in group).strip(), group[0][2]))

    def near(x, y):  # on one text line, or on following lines
        (_, t1, _, b1), (_, t2, _, b2) = sorted((x[1], y[1]), key=lambda box: box[1])
        return x[0] == y[0] and x[2] == y[2] and -0.9 * min(b1 - t1, b2 - t2) < b1 - t2

    # Two links to one address side by side or one under the other can be one link in two pieces (cut at a
    # fixed space; wrapped beside a column set close): main names these addresses.
    doubt = sorted({g[0][2] for g in groups for h in groups if g is not h and any(near(x, y) for x in g for y in h)})
    return [(str(page), text, u) for page, _, _, text, u in sorted(links)], doubt


def as_stored(u, stored):
    """The stored form of a listed address, where Poppler's list differs from the file."""
    if not stored or any(address(x) == u for x in stored):
        return u
    for x in stored:
        if re.sub(r"^https?://", "", u) == address(x) or urllib.parse.unquote(u) == urllib.parse.unquote(address(x)):
            return address(x)
    return u


def main():
    only_addresses = "--addresses" in sys.argv
    if only_addresses:
        sys.argv.remove("--addresses")
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        sys.exit(__doc__)
    pdf = sys.argv[1]
    if not os.path.isfile(pdf):
        sys.exit(f"Cannot read {pdf}.")
    if not shutil.which("pdftohtml"):
        sys.exit("Missing: pdftohtml (part of Poppler, the package that has pdftotext). Without it: `pdfinfo -url FILE` "
                 "lists the targets, but not which text each belongs to.")
    with tempfile.TemporaryDirectory() as tmp:  # -i: no image files are written
        r = subprocess.run(["pdftohtml", "-xml", "-i", "-q", "-nodrm", pdf, os.path.join(tmp, "out")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        path = os.path.join(tmp, "out.xml")
        if r.returncode or not os.path.isfile(path):
            sys.exit(f"pdftohtml failed on {pdf}:\n{r.stderr.strip()}")
        xml = open(path, encoding="utf-8", errors="replace").read()
    text_found = "<text " in xml
    listed = subprocess.run(["pdfinfo", "-url", pdf], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout if shutil.which("pdfinfo") else ""
    # (page, address) of every link the PDF itself lists; the whole rest of the line: an address may hold spaces
    rest = [(page, address(u))
            for page, u in re.findall(r"(?m)^\s*(\d+)\s+Annotation\s+(\S.*?)\s*$", listed)]
    listed_addresses = {u for _, u in rest}
    stored = stored_addresses(pdf)
    found, seen, shown, last, lines = 0, collections.Counter(), collections.Counter(), None, []
    rows = collections.defaultdict(list)  # where on the page the linked words stand: (top, height)
    for number, page in re.findall(r'(?s)<page number="(\d+)"[^>]*>(.*?)</page>', xml):
        before = 0
        texts = [(m.start(), int(m.group(1)), int(m.group(2))) for m in re.finditer(r'<text top="(-?\d+)"[^>]*?height="(\d+)"', page)]
        for piece in re.finditer(r'(?s)<a href="([^"]*)"[^>]*>(.*?)</a>', page):
            target, inner = piece.groups()
            # Two pieces are one link only if no other words stand between them on the page.
            apart = bool(re.sub(r"<[^>]+>|\s+", "", page[before:piece.start()]))
            before = piece.end()
            target = html.unescape(target)
            # A jump inside the document, as pdftohtml writes it for the output named "out". A real
            # address of that spelling is in pdfinfo's list of addresses, and is kept.
            if re.match(r"^out\.html#\d+$", target) and target not in listed_addresses:
                last = None  # its words stand between the link before it and the one after
                continue
            text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", inner))).strip()
            # Printable characters only: this goes to a terminal and into notes.
            # A sign that does not print is an icon from a font; a direction mark (class Cf) is not.
            glyph = any(not c.isprintable() and unicodedata.category(c) != "Cf" for c in text)
            text = "".join(c for c in text if c.isprintable()).strip()
            target = address(target)
            if len(text) > 1:  # one sign can be an icon from a font, on a line of its own
                rows[(number, target)] += [(top, height) for at, top, height in texts[::-1] if at < piece.start()][:1]
            seen[(number, target)] += 1  # every piece: one link can come as several, never as fewer than the PDF's own count
            if apart:
                last = None
            if not text and (number, target) == last:
                if glyph and lines:
                    lines[-1] = (*lines[-1][:3], True)
                continue  # the space before a link's text comes out as a link of its own
            if text and last == (number, target) and lines:
                # More of the link whose line is the last one: its words after a leading space
                # that came out alone, or a second piece (part of it bold, a wrapped line).
                joined = (lines[-1][1] + " " + text).strip()
                lines[-1] = (f"page {number}   \"{joined}\"  ->  {target}", joined, (number, target), lines[-1][3] or glyph)
                continue
            last = (number, target)
            shown[(number, target)] += 1
            lines.append((f"page {number}   " + (f"\"{text}\"" if text else "(no text: an icon or image)") + f"  ->  {target}", text, (number, target), glyph))
            found += 1
    every = {t for _, t in seen} | listed_addresses
    if only_addresses:  # one address a line, each once, as the file stores it: for comparing two files
        print("\n".join(sorted({as_stored(u, stored) for u in every})), end="\n" if every else "")
        return
    # In right-to-left text a link's space, or the stop beside it (a colon, a bracket), can
    # come out as a piece of its own, apart from the link's words. The file's own count settles
    # it: where a page has more lines for an address than link areas, a line that is only a
    # stop goes first, then one without text, each time the one beside the address's words.
    # A line on another sign (an arrow, a dash, a bullet) is never dropped: the sign can be the
    # link itself. Nor is a line without text while the address has such a sign: then the sign
    # can be the stray piece, and the line without text an icon's link. Nor is a line whose
    # text was a sign that does not print: that is an icon from a font.
    # Not by area where pdftohtml gives a link that is no web address of the file's list (a link to another file): it has no area here.
    try:
        placed = by_area(pdf, rest, stored) if {t for _, t in seen} <= listed_addresses else None
    except (ValueError, OverflowError):  # a number in the file that is none
        placed = None
    placed, doubt = placed or (None, [])
    counted = collections.Counter(rest) if placed is None else {}
    worded = lambda at: 0 <= at < len(lines) and any(c.isalnum() for c in lines[at][1])
    for key in [k for k in counted if shown[k] > 1]:
        while shown[key] > counted[key] > 0:
            spare = [(bool(text.strip(" :;,.!?()[]{}\u060c\u061b\u061f")) if text else 2, not any(worded(n) and lines[n][2] == key for n in (at - 1, at + 1)), -at)
                     for at, (_, text, k, glyph) in enumerate(lines) if k == key and not worded(at) and not glyph]
            signs = any(x[0] == 1 for x in spare)
            spare = [x for x in spare if x[0] == 0 or x[0] == 2 and not signs]
            if not spare:
                break
            del lines[-min(spare)[2]]
            shown[key] -= 1
            found -= 1
    if placed is not None:
        lines, found, rest = [(f"page {page}   " + (f"\"{text}\"" if text else "(no text: an icon or image)") + f"  ->  {u}",) for page, text, u in placed], len(placed), []
    print("\n".join(x for x, *_ in lines), end="\n" if lines else "")
    # By the exact address: "/paper" and "/paper/" can be two pages. And by count: an address
    # linked from words and again from an image elsewhere is two links.
    # Page by page: the pieces of one wrapped link must not stand in for a link on another page.
    for (page, u), times in collections.Counter(rest).items():
        for _ in range(times - seen[(page, u)]):
            found += 1
            print(f"page {page}   (" + ("one more link to an address listed above: beside it, or on an image" if seen[(page, u)] else "text not found: an image, or look at the page") + f")  ->  {u}")
        # Poppler gives a link's pieces and a link standing beside it (an icon) in the same way,
        # so they cannot be told apart here: say how many the file holds, and let the page settle it.
        # Not for a link that only wraps: LaTeX, Word and browsers give it one area a text line.
        more = max(times - seen[(page, u)], 0)  # the lines just printed
        listed_here, text_lines, low = shown[(page, u)] + more, 0, None
        for top, height in sorted(rows[(page, u)]):
            text_lines, low = text_lines + (low is None or top > low), max(top if low is None else low, top + height * 3 / 4)  # a subscript is not a line
        if 0 < shown[(page, u)] and max(listed_here, text_lines + more) < times:
            print(f"page {page}   (this page has {times} link areas to this address, {listed_here} listed: one link in pieces (bold in part, wrapped), "
                  f"or more links to it, such as an icon's: look at the page)  ->  {u}")
    if doubt:
        print("NOTE: more than one line above goes to each of these addresses, from places side by side or one under the other. They can be "
              "separate links (an icon's and its text's), or one link the file holds in pieces (cut at a fixed space, or wrapped beside "
              "a column set close to it). Look at the page: " + ", ".join(doubt))
    if placed is None and found:
        try:
            import pypdf  # noqa: F401
            why = "could not be read from this file with certainty (or it holds right-to-left text)"
        except Exception:
            why = "was not read: the pypdf library is not installed (`python3 -m pip install pypdf`)"
        print(f"NOTE: where each link lies on the page {why}, so the lines above go by the text Poppler gives "
              "each link: a line can hold a word that stands beside the link, and one link can come as two lines. Check them against the page.")
    if not found and not text_found:
        print("No links, and no text either (a scan, or text drawn as shapes): read the addresses on the page images.")
        return
    other = sorted((u, as_stored(u, stored)) for u in every if as_stored(u, stored) != u)
    if other:
        print("NOTE: the file stores these addresses differently from the list above, which gives them as Poppler completes them. "
              "Type the stored form in cv.typ; the address is the owner's, a missing \"https://\" included (put a // CONFIRM on it):")
        for u, x in other:
            print(f"    listed: {u}    stored: {x}")
    if every and not stored:
        print("NOTE: the addresses could not be read from the file's own bytes (it is encrypted or packed in a way this does not unpack), "
              "so the list above is Poppler's: an address it shows starting \"http://www.\" may be stored without \"http://\".")
    odd = sorted({u.split(":")[0].lower() for u in every if re.match(r"[A-Za-z][\w+.-]*:", u)} - {"http", "https", "mailto", "tel"})
    if odd:
        print("NOTE: a link here opens something other than a web page, a mail or a phone number (" + ", ".join(o + ":" for o in odd) + "). Do not make it a link in cv.typ: write its text only, and tell the owner.")
    print(f"{found} link(s)." if found else "No links: every address in this PDF is plain text. Link only what the template links by "
          "itself (email, website, profiles), and note in the hand-over that the original had no links.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a CV's letters, whatever this computer's own encoding is
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
