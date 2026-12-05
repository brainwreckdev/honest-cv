#!/usr/bin/env python3
"""Build one self-contained HTML file comparing two CV versions (A and B).

Usage: compare/standalone.py A_ID B_ID --a-name NAME --b-name NAME --out FILE
An id names the page images compare/img/<id>-p<page>.png, which compare/pr-preview.sh renders
("base" and "head"); run that script, it calls this one.
Images are embedded, and flip and side-by-side work without JavaScript, so the file opens
in phone viewers that block scripts.
"""
import argparse, base64, html, re, shutil, subprocess, sys, tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
ap = argparse.ArgumentParser(description="Build a single-file A/B comparison of two CV versions.")
ap.add_argument("a_id")
ap.add_argument("b_id")
ap.add_argument("--a-name", required=True)
ap.add_argument("--b-name", required=True)
ap.add_argument("--out", required=True)
args = ap.parse_args()
a_id, b_id, out = args.a_id, args.b_id, Path(args.out)


def pages(vid):
    n = len(list((here / "img").glob(f"{vid}-p*.png")))
    if not n:
        sys.exit(f"No rendered pages for version {vid} in compare/img: run ./compare/pr-preview.sh again.")
    html = []
    with tempfile.TemporaryDirectory() as tmp:
        for p in range(1, n + 1):
            webp = Path(tmp) / f"{p}.webp"
            if not (here / "img" / f"{vid}-p{p}.png").is_file():
                sys.exit(f"No rendered page {p} for version {vid} in compare/img: run ./compare/pr-preview.sh again.")
            if not shutil.which("cwebp"):
                sys.exit("This needs cwebp: brew install webp, or apt install webp.")
            subprocess.run(["cwebp", "-quiet", "-near_lossless", "60", "-z", "9",
                            str(here / "img" / f"{vid}-p{p}.png"), "-o", str(webp)], check=True)
            data = base64.b64encode(webp.read_bytes()).decode()
            html.append(f'<img alt="Page {p}" src="data:image/webp;base64,{data}">')
    return "\n".join(html)


a_name, b_name = args.a_name, args.b_name

page = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CV compare: __A__ vs __B__</title>
<style>
  :root { --bg:#e9e9e6; --bar:#fff; --ink:#1c1c1c; --muted:#666; --line:#d0d0cc; --a:#b4532a; --b:#2f7f8f; }
  @media (prefers-color-scheme: dark) { :root { --bg:#1e1f20; --bar:#2a2b2d; --ink:#ececec; --muted:#a0a0a0; --line:#484848; } }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink); font:15px/1.4 system-ui, sans-serif; }
  input.state { position:absolute; opacity:0; pointer-events:none; }
  header { position:sticky; top:0; z-index:10; background:var(--bar); border-bottom:1px solid var(--line);
           display:flex; flex-wrap:wrap; gap:8px 14px; align-items:center; padding:8px 12px; }
  .seg { display:flex; border:1px solid var(--line); border-radius:8px; overflow:hidden; }
  .seg label { padding:7px 13px; cursor:pointer; user-select:none; -webkit-user-select:none; }
  .pick .la, .pick .lb { font-weight:600; }
  .hint { color:var(--muted); font-size:12.5px; }
  main { padding:14px 10px 50px; }
  .cols { display:grid; grid-template-columns:1fr; max-width:980px; margin:0 auto; position:relative; }
  .col { grid-area:1 / 1; display:block; cursor:pointer; -webkit-tap-highlight-color:transparent; }
  .col img { display:block; width:100%; height:auto; background:#fff; box-shadow:0 1px 6px rgba(0,0,0,.25); margin-bottom:12px; }
  .cap { display:none; font-weight:600; margin:0 0 8px; }
  .tag { display:inline-block; color:#fff; font-weight:700; border-radius:4px; padding:0 7px; margin-right:6px; }
  .tag.a { background:var(--a); } .tag.b { background:var(--b); }
  .handle, .lswipe { display:none; }
  .js .lswipe { display:block; }

  /* which mode button is active */
  #m-flip:checked ~ header .lflip, #m-side:checked ~ header .lside, #m-swipe:checked ~ header .lswipe { background:var(--ink); color:var(--bar); }

  /* FLIP: both stacked in one cell; only the chosen one is visible, so scroll position holds */
  #m-flip:checked ~ main .col { visibility:hidden; }
  #m-flip:checked ~ #v-a:checked ~ main .col.a, #m-flip:checked ~ #v-b:checked ~ main .col.b { visibility:visible; }
  #v-a:checked ~ header .pick .la { background:var(--a); color:#fff; }
  #v-b:checked ~ header .pick .lb { background:var(--b); color:#fff; }
  #m-side:checked ~ header .pick, #m-swipe:checked ~ header .pick,
  #m-side:checked ~ header .hint, #m-swipe:checked ~ header .hint { display:none; }

  /* SIDE BY SIDE */
  #m-side:checked ~ main .cols { grid-template-columns:1fr 1fr; gap:14px; max-width:1900px; }
  #m-side:checked ~ main .col { grid-area:auto; cursor:default; pointer-events:none; }
  #m-side:checked ~ main .cap { display:block; }

  /* SWIPE (needs JavaScript) */
  #m-swipe:checked ~ main .col { cursor:ew-resize; pointer-events:none; }
  #m-swipe:checked ~ main .col.b { clip-path:inset(0 0 0 var(--cut, 50%)); background:var(--bg); }
  #m-swipe:checked ~ main .cols { touch-action:pan-y; cursor:ew-resize; user-select:none; -webkit-user-select:none; }
  #m-swipe:checked ~ main .handle { display:block; position:absolute; top:0; bottom:0; left:var(--cut, 50%);
           border-left:2px solid var(--ink); z-index:5; pointer-events:none; }
  #m-swipe:checked ~ main .handle::after { content:"◂ ▸"; position:sticky; top:50vh; display:block; width:max-content;
           transform:translateX(-50%); background:var(--ink); color:var(--bar); border-radius:12px; padding:2px 8px; font-size:12px; }
</style>
</head>
<body>
<input class="state" type="radio" name="mode" id="m-flip" checked>
<input class="state" type="radio" name="mode" id="m-side">
<input class="state" type="radio" name="mode" id="m-swipe">
<input class="state" type="radio" name="ver" id="v-a" checked>
<input class="state" type="radio" name="ver" id="v-b">
<header>
  <div class="seg pick"><label class="la" for="v-a">A · __A__</label><label class="lb" for="v-b">B · __B__</label></div>
  <div class="seg"><label class="lflip" for="m-flip">Flip</label><label class="lside" for="m-side">Side by side</label><label class="lswipe" for="m-swipe">Swipe</label></div>
  <span class="hint">Tap the page to flip between A and B</span>
</header>
<main>
  <div class="cols" id="cols">
    <label class="col a" for="v-b"><p class="cap"><span class="tag a">A</span>__A__</p>
__A_PAGES__
    </label>
    <label class="col b" for="v-a"><p class="cap"><span class="tag b">B</span>__B__</p>
__B_PAGES__
    </label>
    <div class="handle"></div>
  </div>
</main>
<script>
document.documentElement.classList.add('js');
(function () {
  var cols = document.getElementById('cols'), drag = false;
  var swipe = document.getElementById('m-swipe'), flip = document.getElementById('m-flip');
  var va = document.getElementById('v-a'), vb = document.getElementById('v-b');
  function move(e) {
    var r = cols.getBoundingClientRect();
    cols.style.setProperty('--cut', Math.max(0, Math.min(100, (e.clientX - r.left) / r.width * 100)) + '%');
  }
  cols.addEventListener('pointerdown', function (e) { if (swipe.checked) { drag = true; cols.setPointerCapture(e.pointerId); move(e); } });
  cols.addEventListener('pointermove', function (e) { if (drag) move(e); });
  cols.addEventListener('pointerup', function () { drag = false; });
  cols.addEventListener('pointercancel', function () { drag = false; });
  document.addEventListener('keydown', function (e) {
    if (e.key === ' ' && flip.checked) { e.preventDefault(); (va.checked ? vb : va).checked = true; }
  });
})();
</script>
</body>
</html>
"""
# One pass, so a name that happens to contain "__B__" is not expanded in turn.
values = {"A_PAGES": pages(a_id), "B_PAGES": pages(b_id), "A": html.escape(a_name), "B": html.escape(b_name)}
page = re.sub(r"__(A_PAGES|B_PAGES|A|B)__", lambda m: values[m.group(1)], page)
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(page, encoding="utf-8")
print(f"{out}  ({out.stat().st_size / 1e6:.2f} MB)  A={a_id}  B={b_id}")
