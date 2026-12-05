#!/usr/bin/env python3
"""One small change at a time: does the import skill's checking see it?

    python3 tests/test_mutations.py [-v]

Builds a short CV in six languages, then the same CV with one thing changed in one line (a
digit, a sign, a separator, a unit, a range turned round), and runs compare_text.py and
number_order.py on the pair. Every change must be reported. A change the scripts are known
not to see is listed in KNOWN with its reason; the run fails on any other miss, and on a
KNOWN entry that is seen after all (take it off the list).

Also builds each CV twice with different margins, so every line breaks elsewhere: the two
must not be reported as different where the list below says the language is quiet.

The choice of changes is fixed (a seeded generator), so a run can be repeated. Standard
library only; needs typst and pdftotext, like the template's other tests.
"""
import os
import random
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, ".claude", "skills", "cv-from-pdf", "scripts")
VERBOSE = "-v" in sys.argv

# Each language: words to pad a line with, and lines holding figures. "{}" pieces of a
# right-to-left line are wrapped in #keep-order, as the skill tells an agent to write them.
FILL = {
    "en": "the team delivered this work for the client over the whole year",
    "ru": "команда выполнила эту работу для клиента в течение всего года",
    "zh": "团队在全年为客户完成了这项工作并取得成果",
    "hi": "टीम ने पूरे वर्ष ग्राहक के लिए यह काम पूरा किया",
    "he": "הצוות השלים את העבודה הזאת עבור הלקוח במשך כל השנה",
    "ar": "أنجز الفريق هذا العمل للعميل على مدار العام كله",
}
LINES = [
    "grew revenue by 35% to $2.5M in 2019 – 2021",
    "cut latency from 120ms to 45ms, about ~30% of budget",
    "error rate <0.05 and uptime >=99.9% over 12 months",
    "managed 1,200 users and €3.75K per month, up +15%",
    "range of -5 to +5 dB and 10 GB – 20 TB of data",
    "phone +1 206 555 0100, room 4/5, version 3.14.2",
    "score 7.5/10 in 2020, then 8.25/10 in 2022",
]
RTL = ("he", "ar")
SIGNS = "~<>=≤≥±+%$€₪"
SWAPS = {"<": ">", ">": "<", "+": "-", "$": "€", "€": "$", "%": "‰", "~": "≈", "≤": "≥", "≥": "≤"}
UNITS = [("ms", "s"), ("GB", "MB"), ("TB", "GB"), ("K", "M"), ("M", "K"), ("dB", "B")]


def changes(line, rng):
    """(name, changed line) for each kind of change this line allows; one of each, chosen by rng."""
    out = []
    digits = [i for i, c in enumerate(line) if c.isdigit()]
    i = rng.choice(digits)
    out.append(("a digit", line[:i] + rng.choice([d for d in "0123456789" if d != line[i]]) + line[i + 1:]))
    pairs = [i for i in digits if i + 1 in digits and line[i] != line[i + 1]]
    if pairs:
        i = rng.choice(pairs)
        out.append(("two digits exchanged", line[:i] + line[i + 1] + line[i] + line[i + 2:]))
    signs = [i for i, c in enumerate(line) if c in SIGNS]
    if signs:
        i = rng.choice(signs)
        out.append(("a sign dropped", line[:i] + line[i + 1:]))
    swaps = [i for i, c in enumerate(line) if c in SWAPS]
    if swaps:
        i = rng.choice(swaps)
        out.append(("a sign changed", line[:i] + SWAPS[line[i]] + line[i + 1:]))
    seps = [m.start(1) for m in re.finditer(r"\d([.,])\d", line)]
    if seps:
        i = rng.choice(seps)
        out.append(("a separator dropped", line[:i] + line[i + 1:]))
        out.append(("a separator changed", line[:i] + ("," if line[i] == "." else ".") + line[i + 1:]))
    units = [(m.start(1), a, b) for a, b in UNITS for m in re.finditer(r"\d ?(" + a + r")\b", line)]
    if units:
        i, a, b = rng.choice(units)
        out.append(("a unit changed", line[:i] + b + line[i + len(a):]))
    spans = [m for m in re.finditer(r"(\S*\d\S*(?: (?:[GMT]B|dB))?) (–) (\S*\d\S*(?: (?:[GMT]B|dB))?)", line) if m.group(1) != m.group(3)]
    if spans:
        m = rng.choice(spans)
        out.append(("a range turned round", line[:m.start()] + f"{m.group(3)} {m.group(2)} {m.group(1)}" + line[m.end():]))
    return out


def typst(text):
    return re.sub(r"([\\#$~<>*_@`\[\]/])", r"\\\1", text)


def cv(lang, lines):
    fill = FILL[lang].split()
    body = []
    for n, line in enumerate(lines):
        if lang in RTL:  # the figures of a line in #keep-order pieces, the words round them in the CV's language
            pieces = re.split(r"( (?:and|to|of|by|in|from|then|over|per|up|about|for|the|room|phone|version|score|range|data|users|budget|months?|uptime|error|rate|grew|revenue|cut|latency|managed),? )", " " + line + " ")
            text = " ".join(f"#keep-order[{typst(p.strip())}]" if any(c.isdigit() for c in p) else fill[(n + k) % len(fill)] for k, p in enumerate(pieces) if p.strip())
        elif lang == "en":
            text = typst(line)
        else:  # the line's figures as written, among words of the language
            text = " ".join(typst(w) if any(c.isdigit() or c in SIGNS for c in w) or w in ("GB", "MB", "TB", "dB", "B", "–") else fill[(n + k) % len(fill)] for k, w in enumerate(line.split()))
        body.append(f"- {FILL[lang]} {text} {FILL[lang]}.")
    return "#import \"style.typ\": *\n#show: cv.with(name: \"Test Person\")\n#header[Test Person][somewhere]\n#section[S]\n" + "\n".join(body) + "\n"


class Builder:
    def __init__(self, tmp):
        self.tmp, self.n, self.styles = tmp, 0, {}

    def build(self, lang, source, margin="16mm"):
        key = (lang, margin)
        if key not in self.styles:
            d = os.path.join(self.tmp, f"{lang}-{margin}")
            os.makedirs(d)
            style = open(os.path.join(ROOT, "style.typ"), encoding="utf-8").read()
            style = style.replace('#let lang = "en"', f'#let lang = "{lang}"', 1).replace("#let margin-x = 16mm", f"#let margin-x = {margin}", 1)
            assert f'#let lang = "{lang}"' in style and f"#let margin-x = {margin}" in style
            open(os.path.join(d, "style.typ"), "w", encoding="utf-8").write(style)
            for f in ("fonts", "icons"):
                os.symlink(os.path.join(ROOT, f), os.path.join(d, f))
            self.styles[key] = d
        d = self.styles[key]
        self.n += 1
        open(os.path.join(d, "cv.typ"), "w", encoding="utf-8").write(source)
        out = os.path.join(d, f"{self.n}.pdf")
        r = subprocess.run(["typst", "compile", "--font-path", "fonts", "--ignore-system-fonts", "cv.typ", out], cwd=d, capture_output=True, text=True)
        if r.returncode:
            sys.exit("typst failed on a test CV:\n" + source + "\n" + r.stderr[-800:])
        return out


def seen(a, b):
    """Which script reports a difference between two PDFs: 'words', 'order', both, or ''."""
    words = subprocess.run([sys.executable, os.path.join(SCRIPTS, "compare_text.py"), a, b], capture_output=True, text=True)
    order = subprocess.run([sys.executable, os.path.join(SCRIPTS, "number_order.py"), a, b], capture_output=True, text=True)
    if words.returncode not in (0, 2) or order.returncode not in (0, 1, 2):
        sys.exit("a checking script crashed:\n" + words.stderr[-600:] + order.stderr[-600:])
    if words.returncode == 2:  # it stopped or had no text to read: that is not a change seen
        sys.exit("compare_text.py compared nothing on a test CV:\n" + words.stdout[-600:])
    # number_order.py: 1 is a pair turned round or to be read on the page; 2 is nothing it could pair, which is not a report.
    return " ".join(x for x, hit in (("words", "Same words in both." not in words.stdout), ("order", order.returncode == 1)) if hit)


# Changes the scripts do not see, each with its reason. (language, kind of change, line number)
KNOWN = {
}
# Languages in which the same CV with other line breaks must compare as the same.
QUIET = ("en", "ru", "zh", "hi")


def main():
    if not re.search(r'name:\s*"Alex Example"', open(os.path.join(ROOT, "cv.typ"), encoding="utf-8").read()):
        print("This repository's cv.typ is not the template's example: the template's checks are skipped.")
        return
    rng = random.Random(20261201)
    missed, unexpected, total, noisy = [], [], 0, []
    with tempfile.TemporaryDirectory() as tmp:
        b = Builder(tmp)
        for lang in FILL:
            base = b.build(lang, cv(lang, LINES))
            same = seen(base, b.build(lang, cv(lang, LINES), margin="24mm"))
            if same:
                noisy.append(lang)
            for n, line in enumerate(LINES):
                for kind, changed in changes(line, rng):
                    total += 1
                    lines = LINES[:n] + [changed] + LINES[n + 1:]
                    hit = seen(base, b.build(lang, cv(lang, lines)))
                    key = (lang, kind, n)
                    if VERBOSE:
                        print(f"{'seen by ' + hit if hit else 'MISSED':16} {lang} line {n} {kind}: {changed}")
                    if not hit and key not in KNOWN:
                        missed.append((key, changed))
                    if hit and key in KNOWN:
                        unexpected.append(key)
    print(f"{total} changes in {len(FILL)} languages: {total - len(missed) - sum(1 for k in KNOWN) + len(unexpected)} seen, {len(KNOWN) - len(unexpected)} known misses, {len(missed)} new misses.")
    for (lang, kind, n), changed in missed:
        print(f"MISSED  {lang}: {kind} in line {n}: \"{LINES[n]}\" -> \"{changed}\"")
    for key in unexpected:
        print(f"NOW SEEN, take it off KNOWN: {key}")
    loud = [x for x in noisy if x in QUIET]
    print("The same CV with other line breaks compares as different in: " + (", ".join(noisy) or "no language")
          + (" (expected for right-to-left: lines to explain, not hidden differences)" if noisy and not loud else ""))
    if loud:
        print("FAIL  line breaks alone give a difference in: " + ", ".join(loud))
    if missed or unexpected or loud:
        sys.exit(1)
    print("all changes accounted for")


if __name__ == "__main__":
    main()
