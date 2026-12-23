#!/usr/bin/env python3
"""Build index.html (the short version) and journal.html (the full detail).

The page deliberately copies the layout and stylesheet of the INCV6 heater
journal (yogisetiawan-eng-incv6-heater-play/journal), so that both journals read
the same way: a sticky Contents rail on the left, numbered h1 sections, plain
full-width figures with an italic caption underneath, and bordered tables.

Usage: python scripts/mkpage.py      (from the repository root)
Needs: pip install markdown
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "JOURNAL.md"
OUT = ROOT / "index.html"
BRIEF_SRC = ROOT / "BRIEF.md"
FULL_OUT = ROOT / "journal.html"
REV = "rev 17 · 23 December 2026"
# bumped whenever viewer.js or viewer.css changes, so browsers do not serve a cached copy
import subprocess as _sp, hashlib as _hl, pathlib as _pl
ASSETV = _hl.sha1(b"".join(_pl.Path(ROOT, f).read_bytes() for f in ("viewer.js", "viewer.css"))).hexdigest()[:8]

# The heater journal's stylesheet, verbatim, plus the rules the 3D view needs.
CSS = """
:root{--ink:#1f2d3d;--mut:#5b6b7b;--line:#d5dde5;--head:#e6eef6;--acc:#1f5fa8}
*{box-sizing:border-box}
body{font-family:Calibri,"Segoe UI",Helvetica,Arial,sans-serif;color:var(--ink);line-height:1.55;margin:0;background:#fbfcfd}
.wrap{display:grid;grid-template-columns:250px minmax(0,1fr);max-width:1240px;margin:0 auto}
aside{position:sticky;top:0;height:100vh;overflow:auto;padding:22px 14px 40px 18px;border-right:1px solid var(--line);background:#fff;font-size:.9em}
aside b{display:block;margin-bottom:8px;font-size:1.05em}
aside a{display:block;color:var(--ink);text-decoration:none;padding:2px 0}
aside a.l2{padding-left:14px;color:var(--mut);font-size:.95em}
aside a:hover{color:var(--acc)}
main{padding:26px 40px 90px;max-width:980px;background:#fff}
h1{font-size:1.55em;margin:1.9em 0 .5em;padding-bottom:6px;border-bottom:2px solid var(--ink)}
h1:first-of-type{margin-top:.2em;font-size:1.9em}
h1.pagetitle{font-size:1.9em;margin:.2em 0 .5em;border-bottom:2px solid var(--ink)}
h1.pagetitle+p em{font-size:.95em}
main h1:not(.pagetitle):first-of-type{margin-top:1.9em;font-size:1.55em}
h2{font-size:1.22em;margin:1.6em 0 .4em;color:#24476b}
p{margin:.4em 0 .7em}
img{max-width:100%;height:auto;display:block;margin:12px auto;border:1px solid #eef1f4}
table{border-collapse:collapse;margin:12px 0 4px;font-size:.95em;width:100%}
td,th{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
th{background:var(--head);font-weight:bold}
tbody tr:nth-child(even) td{background:#f7f9fb}
em{color:var(--mut);font-size:.93em}
.viewer{margin:10px 0 26px}
.hint{font-size:.85em;color:var(--mut);margin:4px 0}
a{color:var(--acc)}
code{background:#eef2f6;padding:0 4px;border-radius:3px;font-size:.92em}
pre{background:#f4f7fa;border:1px solid var(--line);padding:12px 14px;overflow:auto;font-size:.9em}
pre code{background:none;padding:0}
button.see3d{font:inherit;font-size:.62em;vertical-align:middle;margin-left:10px;padding:2px 9px;
 border:1px solid var(--acc);background:#fff;color:var(--acc);border-radius:20px;cursor:pointer}
button.see3d:hover{background:var(--acc);color:#fff}
.jump{background:#eef5fc;border-left:4px solid var(--acc);padding:10px 14px;margin:0 0 18px;font-size:.95em}
@media(max-width:900px){.wrap{display:block}aside{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line)}main{padding:18px}}
"""

VIEWER_FULL = '<div class="viewer"><div class="viewer3d" id="explore"></div></div>'
VIEWER_BRIEF = ('<div class="viewer"><div class="viewer3d" id="explore" '
                'data-cases="A,C12a,S3,S7,C2b,P3,E17"></div></div>')
VIEWER = """<div class="viewer"><div class="viewer3d" id="explore"></div></div>
<p class="hint"><b>Pick an experiment along the top, then look at it three ways.</b>
<b>Look inside</b> cuts a corner off the block of air with the three sliders.
<b>Slice it</b> puts the same data on three movable planes.
<b>Show me what fails</b> deletes everything that passes, so what is left is exactly the air still
below 300 ppm &mdash; the quickest way to see whether a setup works.
Colour runs with the concentration: <b>red and amber below the 300 ppm requirement, green above
it</b>. On the experiments that carry a whole cycle, <b>play the cycle</b> fills the machine up in
front of you and the chart underneath tracks every area.
Each Puroxia has a colour of its own &mdash; unit 1 orange, unit 2 violet &mdash; shared by its two
hoses and the two ports it uses, marked IN and OUT; grey balls are plugged ports. Fans are
<b>green where the proposal adds them</b> and <b>blue where the machine already has them</b>.
Drag to turn, scroll to zoom.</p>
<p><em>Fig. 2 &mdash; every experiment in 3D, with the cycle played out in time.</em></p>"""


# The short page is read by people who have not seen the study, so its hint is plainer.
HINT_BRIEF = """<p class="hint">Pick a run at the top. <b>Red and amber fail, green passes.</b>
<b>Look inside</b> cuts the machine open with three sliders. <b>Slice it</b> shows flat cuts.
<b>Show me what fails</b> keeps only the air that is still below 300 ppm.
<b>Play the cycle</b>, where a run has it, shows the gas filling the machine over time.
Unit 1 is orange and unit 2 is violet, with their hoses and ports. Green fans are new, blue fans are
already in the machine, and grey balls are plugged ports. Drag to turn, scroll to zoom.</p>
<p><em>Fig. 2 &mdash; the machine in 3D, for the main options.</em></p>"""
VIEWER_BRIEF_BLOCK = VIEWER_BRIEF + "\n" + HINT_BRIEF


import json as _json
EXP = _json.load(open("scripts/experiments.json"))
CASES = [e["case"] for e in EXP]
# "Experiment B3" -> its case directory, from the labels in experiments.json
BYLABEL = {e["label"].split()[1]: e["case"] for e in EXP}

def build(src, out, banner, viewer=VIEWER):
    text = src.read_text(encoding="utf-8")
    lines = text.split("\n")
    title = lines[0].lstrip("# ").strip()
    body_md = "\n".join(lines[1:])
    # The markdown carries its own revision line; the page writes its own.
    body_md = re.sub(r"^\*Research journal[^\n]*\*\n", "", body_md, flags=re.M)

    md = markdown.Markdown(extensions=["tables", "md_in_html", "toc"],
                           extension_configs={"toc": {"permalink": False}})
    body = md.convert(body_md)

    # Section levels: the reference journal numbers its sections with h1 and its
    # subsections with h2, so everything shifts up one.
    body = re.sub(r"<(/?)h2(\s|>)", r"<\1H1\2", body)
    body = re.sub(r"<(/?)h3(\s|>)", r"<\1H2\2", body)
    body = body.replace("<H1", "<h1").replace("</H1>", "</h1>")
    body = body.replace("<H2", "<h2").replace("</H2>", "</h2>")

    body = body.replace("<!--VIEWER-->", viewer)

    # Fig. 1 is the region map and already captioned in the markdown; Fig. 2 is the
    # 3D view; the experiment figures run on from 3.
    fig = [2]


    def figures(m):
        """Images become full-width pictures; a trio gets one numbered caption."""
        imgs = re.findall(r'<img alt="(?P<alt>[^"]*)" src="(?P<src>[^"]*)"\s*/?>', m.group(0))
        out = "".join(f'<a href="{src}"><img src="{src}" alt="{alt}" loading="lazy"></a>'
                      for alt, src in imgs)
        if len(imgs) == 1:
            return out
        fig[0] += 1
        who = imgs[0][0].rsplit(" ", 1)[0]
        what = ", ".join(a.rsplit(" ", 1)[-1].replace("H2O2", "H\u2082O\u2082 at 30 min")
                         for a, _ in imgs)
        return f'{out}<p><em>Fig. {fig[0]} &mdash; {html.escape(who)}: {what}.</em></p>'


    body = re.sub(r'<p>(?:\s*<img alt="[^"]*" src="[^"]*"\s*/?>)+\s*</p>', figures, body)


    # Renumber every figure caption in page order, hand-written ones included.
    _fc = [0]
    def _renum(m):
        _fc[0] += 1
        return f"Fig. {_fc[0]} "
    body = re.sub(r"Fig\. \d+ ", _renum, body)


    # Contents rail, from the headings in order.
    nav = []
    for lvl, hid, txt in re.findall(r'<h([12]) id="([^"]+)">(.*?)</h[12]>', body, re.S):
        label = html.escape(re.sub(r"<[^>]+>", "", txt)).strip()
        nav.append(f'<a class="l{lvl}" href="#{hid}">{label}</a>')
    nav = "\n".join(nav)


    def expbtn(m):
        case = BYLABEL.get(m.group("n"))
        if not case:
            return m.group(0)
        return m.group(0)[:-5] + f' <button class="see3d" data-case="{case}">see in 3D</button></h2>'


    body = re.sub(r'<h2 id="[^"]*">Experiment (?P<n>[A-E]?\d+)[^<]*</h2>', expbtn, body)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        f"<!DOCTYPE html><html lang=en><head><meta charset=utf-8>"
        f"<meta name=viewport content='width=device-width,initial-scale=1'>"
        f"<title>{html.escape(title)}</title>\n"
        f'<link rel="stylesheet" href="viewer.css?v={ASSETV}">\n'
        f'<script type="importmap">{{"imports":{{"three":"./lib/three.module.min.js"}}}}</script>\n'
        f"<style>{CSS}</style></head><body><div class=wrap>"
        f"<aside><b>Contents</b>\n{nav}</aside>\n<main>\n"
        f'<h1 class="pagetitle">{html.escape(title)}</h1>\n{banner}\n{body}\n</main></div>\n'
        f'<script type="module" src="viewer.js?v={ASSETV}"></script>\n'
        "<script>document.addEventListener('click', e => {\n"
        "  const b = e.target.closest('.see3d'); if (!b) return;\n"
        "  document.getElementById('explore').scrollIntoView({behavior:'smooth', block:'start'});\n"
        "  document.getElementById('explore').dispatchEvent(new CustomEvent('showcase', {detail: b.dataset.case}));\n"
        "});</script>\n</body></html>\n",
        encoding="utf-8")
    print("wrote", out, out.stat().st_size, "bytes")


BANNER_BRIEF = (f'<p><em>Research journal &middot; {REV}</em></p>'
                '<p class="jump">This is the short version, in plain words: the answer, what to build and what '
                'to check. Every simulation run behind it is in the <a href="journal.html">full journal</a>.</p>')
BANNER_FULL = (f'<p><em>Research journal &middot; {REV}</em></p>'
               '<p class="jump">The full detail, experiment by experiment. '
               '<a href="index.html">&larr; back to the short version</a></p>')

build(BRIEF_SRC, OUT, BANNER_BRIEF, VIEWER_BRIEF_BLOCK)
build(SRC, FULL_OUT, BANNER_FULL)
