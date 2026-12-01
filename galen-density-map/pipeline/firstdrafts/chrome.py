"""Galen Reader (galenreader.com): the one page frame every public page shares (2026-12-01).

One stylesheet (docs/assets/gr.css: one type scale, one palette, light and dark), one script (docs/assets/gr.js), one masthead,
one footer. page.py and landing.py build their pages with these; theme_pages() puts the same frame on the pages other
generators write (the LSJ-Gold, LS-Gold and Term Explorer pages, the findings and the autocorrect tool).

Reader view is the default everywhere. Scholarly view (a switch in the masthead, remembered across pages) shows what a
scholar needs to judge and cite the text: the second rendering, the checks, the methods, the data, the citation and the
names of the maker. Nothing is removed; it is moved off the default view.
"""
from __future__ import annotations

import html
import json
import os
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
DOCS = REPO / "docs"
FD = DOCS / "first-drafts"
SITE = "https://galenreader.com/"
ISSUE_URL = "https://github.com/Montblanctech/Galen/issues/new?template=first-draft-correction.yml"
REPO_URL = "https://github.com/Montblanctech/Galen"
CONCEPT_DOI = "10.5281/zenodo.21561962"
METHODS_DOI = "10.5281/zenodo.24146103"
FRAME = "<!-- gr frame -->"   # marks a page that already carries the frame

# the four printed volumes: number, the works in it, title, formats, one line
VOLS = [
    (1, ["simpl-med"], "On the Mixtures and Powers of Simple Drugs", "Paperback · Hardcover · Kindle",
     "What each plant, mineral and animal remedy does, and how strongly: Galen's pharmacology in eleven books."),
    (2, ["comp-per-genera"], "On the Composition of Drugs by Kind", "Paperback · Hardcover · Kindle",
     "Plasters, salves and dressings, grouped by kind, written again after his first copies burned."),
    (3, ["comp-sec-locos"], "On the Composition of Drugs by Place", "Hardcover · Kindle",
     "Remedies from head to foot: hair, eyes, ears, teeth, chest, gut and joints, in ten books."),
    (4, ["de-antidotis", "theriac-pisonem"], "On Antidotes and On Theriac to Piso", "Paperback · Hardcover · Kindle",
     "The famous theriac and the other antidotes of the imperial court, with Galen's letter to Piso."),
]
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV"}
IN_VOL = {s: v[0] for v in VOLS for s in v[1]}
PRINT_ORDER = [s for v in VOLS for s in v[1]]
NUM_WORDS = {1: "One", 2: "Two", 3: "Three", 4: "Four", 5: "Five", 6: "Six", 7: "Seven", 8: "Eight", 9: "Nine", 10: "Ten",
             11: "Eleven", 12: "Twelve", 13: "Thirteen", 14: "Fourteen", 15: "Fifteen", 16: "Sixteen", 17: "Seventeen",
             18: "Eighteen", 19: "Nineteen", 20: "Twenty"}


def esc(s) -> str:
    return html.escape(str(s or ""), quote=True)


def prefix_for(path: Path) -> str:
    """Relative way from the folder of a page under docs/ back to docs/ ('' for docs/index.html, '../../' for a work page)."""
    try:
        rel = Path(path).resolve().relative_to(DOCS.resolve())
    except ValueError:
        return "../../"
    up = len(rel.parts) - 1
    return "../" * up


def rtime(eng_words: int) -> str:
    m = max(1, round(eng_words / 230))
    if m < 60:
        return f"{m} min"
    h = m / 60
    return "1 hour" if h < 1.5 else f"{round(h)} hours"


def kuhn_label(w: dict) -> str:
    p = str(w.get("kuhn_pages", "")).replace("-", "–")
    return f"Kühn {p}" if re.match(r"[IVX]", p) else f"Kühn {w.get('kuhn_vol', '')} {p}".strip()


def catalog() -> dict[str, dict]:
    """Every work with a page, from its data.json: titles, passages, Greek words, English words, books."""
    out = {}
    for f in sorted(FD.glob("*/data.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        us = d["units"]
        out[f.parent.name] = dict(d["work"], slug=f.parent.name, units=len(us),
                                  grc=sum(int(u.get("n_tokens", 0)) for u in us),
                                  eng=sum(len((r.get("translation") or "").split()) for r in d["renderings"]["A"]),
                                  fail=sum(1 for v in (d.get("checks") or {}).get("units", {}).values() if v.get("verdict") == "fail"),
                                  books=sorted({b for u in us for b in re.findall(r"\d+", str(u.get("books", "")))}, key=int))
    return out


HEAD = """<!doctype html><html lang=en class=no-js><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>{title}</title><meta name=description content="{desc}">{FRAME}
<script>(function(h){{h.className='js';try{{if(localStorage.getItem('gr-scholarly')==='1')h.classList.add('scholarly');if(localStorage.getItem('gr-greek')==='1')h.classList.add('greek')}}catch(e){{}}}})(document.documentElement)</script>
<link rel=preload href="{p}assets/fonts/eb-garamond-latin-400-normal.woff2" as=font type=font/woff2 crossorigin>
<link rel=stylesheet href="{p}assets/gr.css"><link rel=icon href="{p}favicon.png">
<script defer src="{p}assets/gr.js"></script>{extra}</head><body>
<a class=skip href="#main">Skip to the text</a>"""


def head(title: str, desc: str, p: str, extra: str = "") -> str:
    return HEAD.format(title=esc(title), desc=esc(desc), p=p, extra=extra, FRAME=FRAME)


def brand(p: str) -> str:
    return (f'<a class=brand href="{p or "./"}"><img src="{p}assets/img/emblem.webp" alt="" width=40 height=40>'
            f'<div><b>GALEN READER</b><span>Galen of Pergamon in English</span></div></a>')


def mast(p: str, cur: str = "", progress: bool = False) -> str:
    home = p or "./"
    def nav(href, label, key, opt=False):
        return f'<a{" class=opt" if opt else ""} href="{href}"{" aria-current=page" if cur == key else ""}>{label}</a>'
    return ((f"<div class=progress aria-hidden=true></div>" if progress else "")
            + f"""<header class=mast><div class=wrap>{brand(p)}
<nav class=nav aria-label=Main>{nav(p + "first-drafts/", "Library", "lib")}{nav(home + "#books", "The Books", "books", True)}{nav(home + "#galen", "About Galen", "galen", True)}
<button class=vs type=button data-toggle=scholarly data-jump="#scholarly" aria-pressed=false title="Show the methods, the checks and how to cite"><span class=knob></span><span>Scholarly<span class=lbl-long> view</span></span></button></nav>
</div></header>""")


def foot(p: str) -> str:
    home = p or "./"
    return f"""<footer class=foot><div class=wrap><div class=cols>
<div>{brand(p)}
<p style="margin-top:1.2rem;max-width:26rem">Machine translations of Galen's Greek, free to read online beside the Greek, and in four printed volumes.</p></div>
<div><h2>Read</h2><ul><li><a href="{p}first-drafts/">The library</a></li><li><a href="{home}#books">The printed volumes</a></li><li><a href="{home}#galen">About Galen</a></li></ul></div>
<div><h2>The project</h2><ul><li><a href="{home}#scholarly" data-show-sch>How the translations are made</a></li><li><a href="{p}findings/">What the texts say</a></li><li><a href="{ISSUE_URL}">Report a correction</a></li><li><a href="{REPO_URL}">Source and data</a></li></ul></div>
</div><div class=fine>Greek text from First1KGreek (CC BY-SA 4.0). Translations CC BY-SA 4.0. Visits are counted without cookies or personal data. <span class="sch inline">Galen Density Project · William Pepperman · Montblanc Tech LLC · concept DOI <a href="https://doi.org/{CONCEPT_DOI}">{CONCEPT_DOI}</a>.</span></div></div></footer>"""


def cite_line(year: int | str, what: str = "") -> str:
    return (f"Pepperman, W. ({year}). <i>Galen First Drafts</i>{': ' + what if what else ''}. Galen Density Project, Montblanc Tech LLC. "
            f'Concept DOI <a href="https://doi.org/{CONCEPT_DOI}">{CONCEPT_DOI}</a>. Methods preprint: <a href="https://doi.org/{METHODS_DOI}">{METHODS_DOI}</a>.')


# ---------- the frame on pages other generators write ----------
OLD_HOME = re.compile(r'<nav style="font:14px/1\.4 system-ui[^"]*"><a href="[^"]*">&larr; Galen Density Project: all pages</a></nav>')
DOC_TITLE = re.compile(r"<title>(.*?)</title>", re.S)
DESC = re.compile(r'<meta name=["\']?description["\']? content=(["\'])(.*?)\1', re.S)


def frame_page(t: str, p: str, title: str, cap: str = "Galen Density Project") -> str:
    """Put the site frame round a page another generator wrote: the head gains gr.css (after the page's own styles, so the
    page keeps its layout but takes the site's type and colours), the body gains the masthead, a banner and the footer."""
    if FRAME in t:
        return t
    t = OLD_HOME.sub("", t)
    t = t.replace('<link rel="stylesheet" href="' + p + 'site.css">', "").replace(f'<link rel=stylesheet href="{p}site.css">', "")
    t = re.sub(r"<html([^>]*)>", lambda m: "<html" + (m.group(1) if "lang" in m.group(1) else " lang=en") + " class=no-js>", t, count=1)
    if "name=viewport" not in t and 'name="viewport"' not in t:
        t = t.replace("<head>", "<head><meta name=viewport content=\"width=device-width,initial-scale=1\">", 1)
    inject = (FRAME + "<script>(function(h){h.className='js';try{if(localStorage.getItem('gr-scholarly')==='1')h.classList.add('scholarly')}catch(e){}})(document.documentElement)</script>"
              f'<link rel=stylesheet href="{p}assets/gr.css"><link rel=icon href="{p}favicon.png"><script defer src="{p}assets/gr.js"></script>')
    t = t.replace("</head>", inject + "</head>", 1)
    m = re.search(r"<body[^>]*>", t)
    rest = t[m.end():]
    # the banner carries the page's title (and lede, where the page has one): the page's own first heading, kicker and
    # hero go, so nothing is said twice and no second header sits inside the frame
    rest = re.sub(r"<h1[^>]*>.*?</h1>", "", rest, count=1, flags=re.S)
    rest = re.sub(r"<div class=kicker>.*?</div>", "", rest, count=1, flags=re.S)
    lede = ""
    ml = re.search(r'<p class=lede>(.*?)</p>', rest, re.S)
    if ml:
        lede = f"<p class=lede>{ml.group(1)}</p>"
        rest = rest[: ml.start()] + rest[ml.end():]
    mh = re.search(r"<header class=hero[^>]*>", rest)
    if mh:
        end = rest.index("</header>", mh.end())
        rest = rest[: mh.start()] + "<div class=lead-in>" + rest[mh.end(): end] + "</div>" + rest[end + len("</header>"):]
    body_open = "<body class=doc-page>"
    t = t[: m.start()] + body_open + '<a class=skip href="#main">Skip to the text</a>' + mast(p) + \
        f'<header class="whead plain slim"><div class=wrap><div><div class=cap>{esc(cap)}</div><h1>{esc(title)}</h1>{lede}</div></div></header>' + \
        '<main id=main class="wrap doc">' + rest
    t = t.replace("</body>", "</main>" + foot(p) + "</body>", 1)
    return t
