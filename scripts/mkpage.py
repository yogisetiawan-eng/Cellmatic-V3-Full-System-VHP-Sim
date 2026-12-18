#!/usr/bin/env python3
"""Build docs/index.html (the GitHub Pages journal) from JOURNAL.md.

Usage: python mkpage.py            # run from the repository root
Needs: pip install markdown
"""
import html
import pathlib
import re

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "JOURNAL.md"
OUT = ROOT / "docs" / "index.html"

text = SRC.read_text(encoding="utf-8")

# Title and lead come from the top of the document; the page renders its own header.
lines = text.split("\n")
title = lines[0].lstrip("# ").strip()
body_md = "\n".join(lines[1:])

md = markdown.Markdown(extensions=["tables", "attr_list", "toc"],
                       extension_configs={"toc": {"permalink": False}})
body = md.convert(body_md)

# Figures: wrap each image in a <figure> with its alt text as the caption.
def figure(m):
    src, alt = m.group("src"), m.group("alt")
    return ('<figure><a href="%s"><img src="%s" alt="%s" loading="lazy"></a>'
            '<figcaption>%s</figcaption></figure>' % (src, src, alt, html.escape(alt)))

IMG = r'<img alt="(?P<alt>[^"]*)" src="(?P<src>[^"]*)"\s*/?>'

def figblock(m):
    """A paragraph of one or more images becomes a row of figures."""
    figs = [figure(f) for f in re.finditer(IMG, m.group(0))]
    if len(figs) == 1:
        return figs[0]
    return '<div class="figrow">' + "".join(figs) + '</div>'

body = re.sub(r'<p>(?:\s*' + IMG + r')+\s*</p>', figblock, body)

VIEWER = """
<div class="viewer3d" id="explore"></div>
<p class="caption"><em>Fig. 2 &mdash; the same results in 3D. Pick an experiment, drag to turn,
scroll to zoom, and move the three sliders to cut through the machine. Each Puroxia has its own
colour &mdash; unit 1 orange, unit 2 violet &mdash; shared by its cabinet, its two hoses and the two
ports it uses, labelled IN and OUT; grey balls are the plugged ports. Every added fan is a green
disc with an arrow for the way it blows. Where each Puroxia stands on the floor is indicative; what
the simulation contains is the two ports it is connected to.</em></p>
"""
body = body.replace("<!--VIEWER-->", VIEWER)

# A small button on each experiment heading that loads that case into the 3D view.
CASES = ["A", "B", "F1", "F2", "F3", "F4", "F5", "F6"]
def expbtn(m):
    n = int(m.group("n"))
    return (m.group(0)[:-5] +
            f' <button class="see3d" data-case="{CASES[n-1]}">see in 3D</button></h3>')
body = re.sub(r'<h3 id="[^"]*">Experiment (?P<n>\d+)[^<]*</h3>', expbtn, body)

# Numbered captions under the figures of each experiment.
counter = [2]
def numbered(m):
    counter[0] += 1
    return m.group(0).replace("<figcaption>", f"<figcaption>Fig. {counter[0]} &mdash; ", 1)
body = re.sub(r'<div class="figrow">.*?</div>', numbered, body, flags=re.S)

# Side navigation from the level-2 headings.
nav = "\n".join(
    '<a href="#%s">%s</a>' % (i, html.escape(re.sub(r"<[^>]+>", "", t)))
    for i, t in re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body))

CSS = """
:root{--ink:#16202c;--mut:#5d6b7a;--line:#dde3ea;--bg:#fbfcfd;--card:#fff;--accent:#257de0;--warn:#b4530a}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);
 font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
 -webkit-font-smoothing:antialiased}
header.top{background:#11212f;color:#fff;padding:44px 24px 38px}
header.top .in{max-width:1240px;margin:0 auto}
header.top h1{margin:0 0 10px;font-size:30px;line-height:1.25;font-weight:650;letter-spacing:-.01em}
header.top p{margin:0;color:#a9bdd0;max-width:760px}
header.top .meta{margin-top:16px;font-size:13px;color:#7f98ae}
header.top a{color:#8fc3ff}
.wrap{max-width:1240px;margin:0 auto;padding:0 24px;display:grid;grid-template-columns:210px 1fr;gap:40px}
nav{position:sticky;top:0;align-self:start;padding:28px 0;font-size:13.5px;max-height:100vh;overflow:auto}
nav a{display:block;color:var(--mut);text-decoration:none;padding:5px 10px;border-left:2px solid transparent;border-radius:0 4px 4px 0}
nav a:hover{color:var(--accent);border-left-color:var(--accent);background:#f0f6fd}
main{padding:28px 0 90px;min-width:0}
h2{margin:46px 0 14px;font-size:22px;font-weight:650;letter-spacing:-.01em;padding-bottom:8px;border-bottom:1px solid var(--line);scroll-margin-top:16px}
h3{margin:34px 0 10px;font-size:17.5px;font-weight:650;scroll-margin-top:16px}
p,li{color:#28384a}
a{color:var(--accent)}
hr{border:0;border-top:1px solid var(--line);margin:40px 0}
table{border-collapse:collapse;width:100%;margin:16px 0;font-size:14.5px;background:var(--card);
 border:1px solid var(--line);border-radius:8px;overflow:hidden}
th,td{padding:9px 12px;text-align:left;border-bottom:1px solid var(--line);vertical-align:top}
th{background:#f2f6fa;font-weight:620;font-size:13.5px}
tbody tr:last-child td{border-bottom:0}
code{background:#eef2f7;padding:1px 5px;border-radius:4px;font-size:13.5px}
pre{background:#11212f;color:#dde8f2;padding:16px 18px;border-radius:8px;overflow:auto;font-size:13.5px}
pre code{background:none;color:inherit;padding:0}
blockquote{margin:16px 0;padding:10px 16px;border-left:3px solid var(--warn);background:#fff8f0;color:#5b4530}
figure{margin:18px 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px}
figure img{width:100%;height:auto;display:block;border-radius:6px}
figcaption{font-size:13px;color:var(--mut);padding:8px 4px 2px}
p.caption{font-size:13px;color:var(--mut);margin:-6px 0 22px}
button.see3d{font:inherit;font-size:12px;vertical-align:middle;margin-left:10px;padding:2px 9px;
 border:1px solid var(--accent);background:#fff;color:var(--accent);border-radius:20px;cursor:pointer}
button.see3d:hover{background:var(--accent);color:#fff}
.figrow{display:grid;grid-template-columns:repeat(auto-fit,minmax(480px,1fr));gap:14px;margin:18px 0}
.figrow figure{margin:0}
@media(max-width:900px){.wrap{grid-template-columns:1fr;gap:0}nav{position:static;max-height:none;
 border-bottom:1px solid var(--line);display:flex;flex-wrap:wrap;gap:4px}nav a{border-left:0}}
"""

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    "<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
    "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">\n"
    "<link rel=\"stylesheet\" href=\"viewer.css\">\n"
    "<script type=\"importmap\">{\"imports\":{\"three\":\"./lib/three.module.min.js\"}}</script>\n"
    "<title>%s</title>\n<style>%s</style>\n</head>\n<body>\n"
    "<header class=\"top\"><div class=\"in\"><h1>%s</h1>\n"
    "<p>Hydrogen peroxide vapour through the whole CCS10 \u2014 all four cabinets, the Instrument "
    "Shelf FLO and the Instrument Shelf RX \u2014 sterilised as one open chamber.</p>\n"
    "<div class=\"meta\">Eight simulated experiments. Every number comes from a run in "
    "<a href=\"https://github.com/yogisetiawan-eng/Cellmatic-V3-Full-System-VHP-Sim\">this "
    "repository</a>; nothing is illustrative.</div></div></header>\n"
    "<div class=\"wrap\">\n<nav>%s</nav>\n<main>\n%s\n</main>\n</div>\n"
    "<script type=\"module\" src=\"viewer.js\"></script>\n"
    "<script>document.addEventListener('click', e => {\n"
    "  const b = e.target.closest('.see3d'); if (!b) return;\n"
    "  document.getElementById('explore').scrollIntoView({behavior:'smooth', block:'start'});\n"
    "  document.querySelector(`#explore button[data-c=\"${b.dataset.case}\"]`)?.click();\n"
    "});</script>\n</body>\n</html>\n"
    % (html.escape(title), CSS, html.escape(title), nav, body),
    encoding="utf-8")
print("wrote", OUT, OUT.stat().st_size, "bytes")
