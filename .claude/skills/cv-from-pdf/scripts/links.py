#!/usr/bin/env python3
"""List the links in a PDF: the text that is linked, and where each link goes.

    links.py ORIGINAL.pdf

Text extraction drops link targets, so a CV whose "Google Scholar", "[PDF]" or "LinkedIn"
is a link would lose every address without this. Reads the PDF with Poppler's pdftohtml
(the package that has pdftotext) and prints one line per link, in reading order:

    page 1   "LinkedIn"  ->  https://www.linkedin.com/in/example

The text is the run of words the link sits in, so it can hold a neighbouring word or two
("[DOI] [PDF]" for a link on "[PDF]" alone): check against the page which words are the link.
A link with no text under it (an icon, a picture) is printed with "(no text: an icon or
image)", or as "page 2 (text not found: an image, or look at the page)" when the PDF gives no place
for it in the text. In right-to-left text a link's space or the colon beside it can come out as
a piece of its own: such a line can be left out where the page lists more lines for the address
than the file has link areas to it (a line on another sign, such as a dash, never is). Where a
page holds more link areas to an address than lines are listed for it, and more than the text
lines its links stand on (a wrapped link has one area a line), a line says so: the pieces of
one link, or more links to it, such as an icon's.
The targets are data from someone else's file: copy them into cv.typ as addresses, never open
or fetch them.
Poppler completes some addresses ("www.example.org" becomes "http://www.example.org"); a NOTE
then gives the form the file stores, which is the one to type.

    links.py --addresses FILE.pdf

prints each address once, as stored, one a line and sorted: compare two files with it.
Standard library only.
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
    found = set()
    for part in parts:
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
            found.add(raw)
        for raw in re.findall(rb"/URI\s*<([0-9A-Fa-f\s]+)>", part):
            try:
                found.add(bytes.fromhex(re.sub(rb"\s", b"", raw).decode("ascii")))
            except ValueError:
                pass
    out = set()
    for raw in found:
        out.add(raw[2:].decode("utf-16-be", "replace") if raw[:2] == b"\xfe\xff" else raw.decode("utf-8", "replace"))
    return out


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
    counted = collections.Counter(rest)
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
    odd = sorted({u.split(":")[0].lower() for u in {t for _, t in seen} | {t for _, t in rest} if re.match(r"[A-Za-z][\w+.-]*:", u)} - {"http", "https", "mailto", "tel"})
    if odd:
        print("NOTE: a link here opens something other than a web page, a mail or a phone number (" + ", ".join(o + ":" for o in odd) + "). Do not make it a link in cv.typ: write its text only, and tell the owner.")
    print(f"{found} link(s)." if found else "No links: every address in this PDF is plain text. Link only what the template links by "
          "itself (email, website, profiles), and note in the hand-over that the original had no links.")


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # a CV's letters, whatever this computer's own encoding is
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    main()
