"""Build the site front page (docs/index.html) and the drafts index (docs/first-drafts/index.html).

2026-11-10: a front page for readers, not only for researchers. Every quotation is copied verbatim from
rendering A of a unit that passed the machine checks (the script refuses a quote it cannot find in a
passing unit); every number is read from the outputs. Nothing here is model-written.

Usage: python -X utf8 landing.py
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

from common import REPO, WORKS, draft_words, out_dir

DOCS = REPO / "docs"
FD = DOCS / "first-drafts"
GDM_OUT = REPO / "galen-density-map" / "outputs" / "firstdrafts"

# (slug, unit_id, verbatim excerpt of rendering A). Order = reading order on the page.
QUOTES = [
    ("de-humero", "K18a.346-347", "I was indeed somewhat amazed that he had not seen it at all, while of those after him who say they have seen it, one did so once, another twice, but none so many times as we have up to now."),
    ("adversus-lycum", "K18a.198", "having read the first expositions of his commentaries on the Aphorisms, I could no longer bear to read the rest of the book"),
    ("hirudinibus", "K11.317", "Those newly caught must be kept for one day, with a little blood thrown in to them for nourishment"),
    ("comp-per-genera", "K13.369-370", "For this discourse of mine is addressed above all to my companions, who have asked me now to write these things a second time, after the loss of the earlier ones."),
    ("in-hipp-salubri", "K15.176-177", "they are compelled to use whatever each of them happens to have at hand."),
    ("purgantium-facultate", "K11.323-324", "as wickedness increased over time, there was no longer anything either undared or unsaid among human beings"),
    ("quos-quibus", "K11.343-344", "one must anticipate by evacuating them at the onset of spring"),
    ("morbi-temporibus", "K7.440", "Of the whole disease, then, we conceive periods analogous to the ages of living beings"),
    ("difficultate-respirationis", "K7.753-754", "what is according to nature is one thing, and is as it were a rule and a measure"),
    ("de-plenitudine", "K7.520-521", "a young man in good condition and a quite small child cannot carry the same weight"),
    ("in-hipp-acut", "K15.520-521", "Hippocrates, accordingly, is seen to have begun from the least dangerous fomentation, which is both the least biting and moist"),
    ("adversus-typos", "K7.475-476", "Thus, at any rate, they used to call certain periods Olympic and Pythian."),
    ("de-comate", "K7.650-651", "they abound in the summer season, and in hotter regions, and in the age of those in their prime"),
]
# works with no complete translation in any modern language (census + literature check 2026-11-10/11; each page names the earlier ones)
NO_COMPLETE_MODERN = {"comp-per-genera", "difficultate-respirationis", "in-hipp-salubri", "purgantium-facultate", "morbi-temporibus", "in-hipp-acut"}
WORDS = {3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten", 11: "eleven", 12: "twelve", 13: "thirteen", 14: "fourteen", 15: "fifteen"}
N_WORKS = len(QUOTES)
N_W = WORDS.get(N_WORKS, str(N_WORKS))
N_NONE_W = WORDS.get(len(NO_COMPLETE_MODERN), str(len(NO_COMPLETE_MODERN)))
PB = re.compile(r"\s*\[\d+\]\s*")


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def unit_text(slug: str, uid: str) -> tuple[str, str]:
    d = json.loads((FD / slug / "data.json").read_text(encoding="utf-8"))
    a = {r["unit_id"]: r["translation"] for r in d["renderings"]["A"]}
    verdict = d["checks"]["units"].get(uid, {}).get("verdict")
    return PB.sub(" ", a[uid]).replace("  ", " "), verdict


APART = ["simpl-med", "comp-sec-locos", "de-antidotis", "theriac-pisonem"]   # works published in parts or outside the series
# (configs/pages/<slug>.json, else configs/<slug>.json, with "parts"); listed on the drafts index, not counted among the works above
# (simpl-med 2026-11-28; Composition by Place, On Antidotes, On Theriac to Piso 2026-11-29)


def apart_config(slug: str) -> dict | None:
    here = Path(__file__).resolve().parent / "configs"
    for p in (here / "pages" / f"{slug}.json", here / f"{slug}.json"):
        if p.exists():
            c = json.loads(p.read_text(encoding="utf-8"))
            if c.get("parts"):
                return c
    return None


def apart_html() -> str:
    out = []
    for slug in APART:
        c = apart_config(slug)
        if not (FD / slug / "index.html").exists() or not c:
            continue
        n_u = n_w = n_f = 0
        for ps in c["parts"]:
            o = GDM_OUT / ps["slug"]
            n_u += json.loads((o / "units_meta.json").read_text(encoding="utf-8"))["n_units"]
            n_w += sum(int(json.loads(l).get("n_tokens", 0)) for l in (o / "units.jsonl").open(encoding="utf-8") if l.strip())
            n_f += ((json.loads((o / "checks.json").read_text(encoding="utf-8")).get("summary") or {}).get("unit_verdicts") or {}).get("fail", 0)
        if slug == "simpl-med":
            out.append(f'<p class=warn><a href="{slug}/">{esc(c["title_eng"])}</a> (<em>{esc(c["title_lat"])}</em>), books 1–11, Kühn {esc(c["kuhn_pages"])}: '
                       f'{n_u} passages, {n_w:,} Greek words, {n_f} failing two or more checks, with a flags line on each passage. Drafted in two halves, books 1–5 and 6–11, '
                       f'each checked as its own run; books 6–11 were drafted with a glossary of Galen\'s own terms from books 1–5. It is listed here apart and is not counted in the numbers above.</p>')
            continue
        cite = (c.get("page_text") or {}).get("cite_tail") or f'Kühn {c["kuhn_vol"]} {c["kuhn_pages"]}'
        out.append(f'<p class=warn><a href="{slug}/">{esc(c["title_eng"])}</a> (<em>{esc(c["title_lat"])}</em>), {esc(cite.replace("-", "–"))}: '
                   f'{n_u} passages, {n_w:,} Greek words, {n_f} failing two or more checks, with a flags line on each passage. {esc(c.get("apart_note", ""))}'
                   f'{" " if c.get("apart_note") else ""}It is listed here apart and is not counted in the numbers above.</p>')
    return "".join(out)


def counts(slug: str) -> tuple[int, int, int]:
    m = json.loads((out_dir(slug) / "units_meta.json").read_text(encoding="utf-8"))
    c = json.loads((out_dir(slug) / "checks.json").read_text(encoding="utf-8")).get("summary", {})
    return m["n_units"], draft_words(slug), (c.get("unit_verdicts") or {}).get("fail", 0)   # drafted words, not the whole TEI (2026-11-11)


def v3_tiers() -> dict[str, int]:
    import csv
    rows = list(csv.DictReader((REPO / "galen-density-map" / "outputs" / "phase3" / "punch_list_v3.csv").open(encoding="utf-8")))
    key = next(k for k in rows[0] if k in ("tier_v3", "v3_tier", "tier"))
    out: dict[str, int] = {}
    for r in rows:
        out[r[key]] = out.get(r[key], 0) + 1
    out["_total"] = len(rows)
    return out


CSS = """
:root{--bg:#faf7f0;--ink:#1f1b16;--muted:#6b6257;--rule:#e4ddd0;--card:#fffdf8;--accent:#7a1f1f;--accent-ink:#fff;--thin:#c98a2b;--none:#a33}
@media(prefers-color-scheme:dark){:root{--bg:#16130f;--ink:#e9e2d6;--muted:#a39a8e;--rule:#3a332b;--card:#1e1a15;--accent:#d9705f;--accent-ink:#16130f;--none:#e2867a}}
*{box-sizing:border-box}
html{background:var(--bg)}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.65 Georgia,"Iowan Old Style","Palatino Linotype",serif}
a{color:var(--accent)}
.wrap{max-width:62rem;margin:0 auto;padding:0 1.25rem}
.sans{font-family:system-ui,-apple-system,"Segoe UI",sans-serif}
.kicker{font:600 13px/1 system-ui,-apple-system,"Segoe UI",sans-serif;letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}
header.hero{padding:4.5rem 0 3rem;border-bottom:1px solid var(--rule)}
.hero h1{font-size:clamp(2.2rem,5.5vw,3.6rem);line-height:1.08;margin:.8rem 0 1.2rem;font-weight:600;letter-spacing:-.01em;max-width:16ch}
.hero p.lede{font-size:1.2rem;max-width:40rem;margin:0 0 1.6rem;color:var(--ink)}
.hero .facts{display:flex;flex-wrap:wrap;gap:2.2rem;margin:2rem 0 0;padding:0;list-style:none}
.hero .facts li b{display:block;font:600 1.9rem/1.1 Georgia,serif}
.hero .facts li span{font:14px/1.3 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted)}
.btns{display:flex;flex-wrap:wrap;gap:.7rem}
.btn{display:inline-block;font:600 15px/1 system-ui,-apple-system,"Segoe UI",sans-serif;padding:.85rem 1.25rem;border-radius:999px;text-decoration:none;border:1px solid var(--accent)}
.btn.primary{background:var(--accent);color:var(--accent-ink)}
.btn.ghost{color:var(--accent)}
section{padding:3.2rem 0;border-bottom:1px solid var(--rule)}
section h2{font-size:1.7rem;line-height:1.2;margin:.5rem 0 .6rem;font-weight:600}
section .intro{max-width:40rem;color:var(--muted);margin:0 0 2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(17.5rem,1fr));gap:1.1rem}
.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--rule);border-radius:14px;padding:1.3rem 1.3rem 1.1rem;text-decoration:none;color:var(--ink);transition:border-color .15s,transform .15s}
.card:hover{border-color:var(--accent);transform:translateY(-2px)}
.card h3{font-size:1.18rem;line-height:1.3;margin:0 0 .25rem;font-weight:600}
.card .lat{font-style:italic;color:var(--muted);font-size:.9rem;line-height:1.4;margin-bottom:1rem}
.card blockquote{margin:0 0 1rem;padding:0 0 0 .9rem;border-left:3px solid var(--accent);font-size:1rem;line-height:1.55;flex:1}
.card .meta{font:13px/1.4 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted);display:flex;justify-content:space-between;gap:.5rem}
.card .meta .go{color:var(--accent);font-weight:600}
.warn{font:14px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted);max-width:44rem;margin:1.6rem 0 0}
.gap{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:2.5rem;align-items:center}
@media(max-width:760px){.gap{grid-template-columns:1fr}}
.bar{display:flex;height:2.6rem;border-radius:8px;overflow:hidden;border:1px solid var(--rule)}
.bar div{height:100%}
.legend{list-style:none;padding:0;margin:1rem 0 0;font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
.legend li{display:flex;gap:.6rem;align-items:baseline;margin:.35rem 0}
.legend i{width:.8rem;height:.8rem;border-radius:3px;flex:none;display:inline-block;transform:translateY(1px)}
.legend b{font-variant-numeric:tabular-nums;min-width:3.2rem;display:inline-block}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(12rem,1fr));gap:1.4rem;counter-reset:s;margin:0;padding:0;list-style:none}
.steps li{counter-increment:s;font-size:1rem}
.steps li::before{content:counter(s);display:inline-grid;place-items:center;width:2rem;height:2rem;border-radius:50%;border:1px solid var(--accent);color:var(--accent);font:600 14px/1 system-ui,sans-serif;margin-bottom:.6rem}
.steps b{display:block;font-size:1.05rem;margin-bottom:.2rem}
.tools{list-style:none;padding:0;margin:0;display:grid;gap:.9rem}
.tools li{font-size:1rem}
.tools a.t{font-weight:600}
footer{padding:2.2rem 0 3rem;font:14px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif;color:var(--muted)}
code{font-size:.9em;background:var(--rule);padding:0 .3em;border-radius:4px;overflow-wrap:anywhere}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
"""


def head(title: str, prefix: str) -> str:
    return (f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>{esc(title)}</title><meta name=description content=\"{N_W.capitalize()} works of Galen with no complete published English translation by a scholar that we know of, as machine first drafts with the Greek beside them.\">"
            f"<link rel=stylesheet href=\"{prefix}site.css\"></head><body>")


def cards(prefix: str) -> str:
    out = []
    for slug, uid, q in QUOTES:
        w = WORKS[slug]
        text, verdict = unit_text(slug, uid)
        assert q in text, (slug, uid, q[:40])
        assert verdict == "pass", (slug, uid, verdict)
        n_units, n_words, n_fail = counts(slug)
        page = next((f.name for f in sorted((FD / slug).glob("book-*.html")) if f'id="{uid}"' in f.read_text(encoding="utf-8")), "")
        out.append(f'<a class=card href="{prefix}{slug}/{page}#{esc(uid)}"><h3>{esc(w["title_eng"])}</h3><div class=lat>{esc(w["title_lat"])}</div>'
                   f'<blockquote>“{esc(q[0].upper() + q[1:])}”</blockquote>'
                   + (f'<div class=lat>{esc(w["authorship"])}</div>' if w.get("authorship") else "")
                   + f'<div class=meta><span>{n_words:,} Greek words · Kühn {esc(w["kuhn_vol"])}</span><span class=go>Read →</span></div></a>')
    return "<div class=grid>" + "".join(out) + "</div>"


def highlights(n: int = 6) -> str:
    """Front-page section from docs/findings/findings.json (findings_page.py; already sorted, most interesting first)."""
    import json as _json
    f = DOCS / "findings" / "findings.json"
    if not f.exists():
        return ""
    rows = _json.loads(f.read_text(encoding="utf-8"))
    top = [r for r in rows if r.get("r", 0) >= 5][:n]
    if not top:
        return ""
    cards_ = "".join(f'<a class=card href="{esc(r["h"][3:] if r["h"].startswith("../") else r["h"])}"><h3>{esc(r["t"])}</h3><div class=lat>{esc(r["wt"])} · {esc(r["l"])}</div>'
                     f'<blockquote>{esc(r["s"])}</blockquote><div class=meta><span>{esc(r["c"]).replace("_", " ")}</span><span class=go>Read the passage →</span></div></a>'
                     for r in top)
    return (f"""<section><div class=wrap>
<div class=kicker>Inside the drafts</div>
<h2>What the drafts say</h2>
<p class=intro>{len(rows):,} items catalogued from the {N_W} works: people, lost books, recipes, cases, prices and measures, each linked to its passage. A few of the most striking are below. They were found by model readers in unverified drafts, so treat each as a pointer to the passage, not a finding to cite.</p>
<div class=grid>{cards_}</div>
<div class=btns style="margin-top:1.4rem"><a class="btn primary" href="findings/">All {len(rows):,} items</a></div>
</div></section>
""")


# Cloudflare Web Analytics (cookieless, no personal data; site montblanctech.github.io registered 2026-11-11). The token is the
# public site tag that every visitor's browser sees; it is not a secret.
BEACON = ("<!-- Cloudflare Web Analytics --><script defer src='https://static.cloudflareinsights.com/beacon.min.js' "
          "data-cf-beacon='{\"token\": \"f9fe8afc1b6944d1b3d77d259e01d445\"}'></script><!-- End Cloudflare Web Analytics -->")


def add_beacon() -> int:
    """Put the counter into every public HTML page under docs/ (idempotent; lab-only folders and the verification file skipped)."""
    n = 0
    for f in DOCS.rglob("*.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in NOT_PUBLIC or rel.startswith("google"):
            continue
        t = f.read_text(encoding="utf-8")
        if "cloudflareinsights.com/beacon" in t or "</head>" not in t:
            continue
        f.write_text(t.replace("</head>", BEACON + "</head>", 1), encoding="utf-8")
        n += 1
    return n


MOBILE = ("<meta name=viewport content='width=device-width,initial-scale=1'>"
          "<style>table{display:block;max-width:100%;overflow-x:auto}code,pre{overflow-wrap:anywhere}</style>")


def add_mobile() -> int:
    """Pages built without a viewport (the LSJ-Gold and LS-Gold leaderboards): add one, and let wide tables scroll inside the page."""
    n = 0
    for f in DOCS.rglob("*.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in NOT_PUBLIC or rel.startswith("google"):
            continue
        t = f.read_text(encoding="utf-8")
        if "</head>" not in t:
            continue
        add = ""
        if "name=viewport" not in t and 'name="viewport"' not in t:
            add += MOBILE.split("<style>")[0]
        if "<table" in t and "table{display:block;max-width:100%" not in t and rel.split("/")[0] not in ("first-drafts", "findings") and rel != "index.html":
            add += "<style>" + MOBILE.split("<style>")[1]
        if add:
            f.write_text(t.replace("</head>", add + "</head>", 1), encoding="utf-8")
            n += 1
    return n


def _public_pages():
    for f in DOCS.rglob("*.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in NOT_PUBLIC or rel.startswith("google") or rel == "index.html":
            continue
        yield f, rel


def add_home_link() -> int:
    """Pages with no link back to the front page (the LSJ-Gold, LS-Gold and Term Explorer pages, which their own
    generators write): add one line at the top. A reader who arrives from a shared link has no other way to the rest
    of the site (2026-11-13 site audit). Idempotent: a page that already links to the front page is left alone."""
    n = 0
    for f, rel in _public_pages():
        up = "../" * rel.count("/")
        t = f.read_text(encoding="utf-8")
        if re.search(r"""href=["']?""" + re.escape(up) + r"""(?:index\.html)?(?=["'\s>#])""", t):
            continue
        m = re.search(r"<body[^>]*>", t)
        if not m:
            continue
        nav = (f'<nav style="font:14px/1.4 system-ui,-apple-system,sans-serif;margin:.8rem 0">'
               f'<a href="{up}">&larr; Galen Density Project: all pages</a></nav>')
        f.write_text(t[:m.end()] + nav + t[m.end():], encoding="utf-8")
        n += 1
    return n


def add_labels() -> int:
    """Search boxes with no label (the Term Explorer pages): a screen reader announced them only as "edit text".
    Give each an aria-label (2026-11-13 site audit). Idempotent."""
    n = 0
    for f, rel in _public_pages():
        t = f.read_text(encoding="utf-8")
        new = re.sub(r"<input (?![^>]*aria-label)([^>]*type=search[^>]*|[^>]*placeholder=[^>]*)>",
                     lambda m: f'<input aria-label="Search" {m.group(1)}>', t)
        if new != t:
            f.write_text(new, encoding="utf-8")
            n += 1
    return n


def main() -> None:
    (DOCS / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
    slugs = [s for s, _, _ in QUOTES]
    # every headline number comes from facts.json, recomputed here from the data (pipeline/facts.py, 2026-11-11)
    sys.path.insert(0, str(REPO / "galen-density-map" / "pipeline"))
    import facts as FX
    FX.build()
    F = {k: f["value"] for k, f in FX.load().items()}
    assert F["first_drafts.works"] == N_WORKS, f"{F['first_drafts.works']} published works but {N_WORKS} front-page quotes: add or drop a QUOTES row"
    total_words = F["first_drafts.greek_words"]
    assert total_words == sum(counts(s)[1] for s in slugs), "facts.json and the per-work counts disagree"
    none_, thin, art, total = F["punchlist_v3.no_entry"], F["punchlist_v3.thin_all"], F["punchlist_v3.artifact_suspect"], F["punchlist_v3.total"]
    seg = lambda n, c: f'<div style="width:{100 * n / total:.2f}%;background:{c}" title="{n}"></div>'

    page = head("Galen in English: machine first drafts", "") + f"""
<header class=hero><div class=wrap>
<div class=kicker>Galen Density Project</div>
<h1>Galen in English: machine first drafts</h1>
<p class=lede>Galen of Pergamon was a doctor in second-century Rome, and more of his writing survives than of any other ancient Greek author. Much of it has never been translated into English in full by a scholar. Here are {N_W} such works, put into English by machine: rough, unchecked by any scholar, and readable today. Several of them also have an unreviewed machine translation into English at Source Library (sourcelibrary.org), posted during 2026; each work's page says which.</p>
<div class=btns><a class="btn primary" href="first-drafts/">Start reading</a><a class="btn ghost" href="#how">How they were made</a></div>
<ul class=facts><li><b>{N_WORKS}</b><span>works with no complete English translation by a scholar</span></li><li><b>{total_words:,}</b><span>words of Greek</span></li><li><b>2</b><span>independent machine translations of each passage</span></li></ul>
</div></header>

<section><div class=wrap>
<div class=kicker>The works</div>
<h2>{N_W.capitalize()} works from the Galenic corpus</h2>
<p class=intro>Each quotation below is copied from the draft as it stands, from a passage that passed all the machine checks. Click a card to start reading there.</p>
{cards("first-drafts/")}
<p class=warn>These are machine first drafts. No scholar has checked them yet; they are for reading and for correcting, not for quoting as Galen's words. Every page keeps the Greek, a second translation and the checks one click away, under <em>Scholar view</em>.</p>
</div></section>

{highlights()}<section><div class=wrap><div class=gap>
<div><div class=kicker>Why nobody had done it</div>
<h2>Galen's words fall through the dictionary</h2>
<p>Galen wrote in a specialist Greek full of drug names, anatomy and rare technical words. The standard Greek–English dictionary (LSJ) covers many of those words thinly or not at all. That gap makes him hard to translate, for people and for machines: earlier research found that the rarer a passage's terminology, the worse machine translation of Galen does.</p>
<p class=sans style="font-size:15px;color:var(--muted)">From the project's list of {total:,} words that are distinctive to Galen and thinly glossed, sorted by machine (the lemmatizer Dilemma and two model readers), not yet checked by a person. <a href="galen-terms/">Look any word up in the Term Explorer</a>.</p></div>
<div><div class=bar>{seg(thin, "var(--thin)")}{seg(none_, "var(--none)")}{seg(art, "var(--rule)")}</div>
<ul class=legend><li><i style="background:var(--thin)"></i><b>{thin:,}</b> words with only a thin, one-sense entry</li><li><i style="background:var(--none)"></i><b>{none_:,}</b> words with no entry in the digital LSJ</li><li><i style="background:var(--rule)"></i><b>{art:,}</b> probable software errors, set aside</li></ul></div>
</div></div></section>

<section id=how><div class=wrap>
<div class=kicker>Method</div>
<h2>How they were made</h2>
<ol class=steps>
<li><b>The Greek</b>The text comes from Kühn's 1820s edition, as digitised by the First1KGreek project, and is shown beside every passage.</li>
<li><b>Two translations</b>Two language models (both Anthropic's) translated each passage separately, with the same instructions, the neighbouring passages for context, and no dictionary or glossary.</li>
<li><b>Three checks</b>Each passage is translated back into Greek, the two versions are compared term by term, and a model judge tests the technical terms against the dictionary.</li>
<li><b>Failures kept</b>Nothing is hidden or smoothed over. Passages that fail the checks stay on the page, marked. The checks are automated agreement tests, not a reading of the Greek: a mark says the machines disagreed, and an unmarked passage has not been checked by a person either.</li>
</ol>
<p class=warn>Found a mistake? <a href="https://github.com/Montblanctech/Galen/issues/new?template=first-draft-correction.yml">Report a correction</a>; that is what these drafts are for.</p>
</div></section>

<section><div class=wrap>
<div class=kicker>For researchers</div>
<h2>Data, benchmarks and tools</h2>
<ul class=tools>
<li><a class=t href="lsj-gold/">LSJ-Gold leaderboard</a> — lemmatizer accuracy on the dictionary-cited stratum of Ancient Greek (LSJ-Gold {F['lsjgold.version']}: {F['lsjgold.loci']:,} relocated loci over {F['lsjgold.authors']} authors, CC BY 4.0). <a href="lsj-gold/leaderboard.json">JSON</a>.</li>
<li><a class=t href="ls-gold/">LS-Gold leaderboard</a> — the Latin twin: lemmatizer accuracy on the words Lewis &amp; Short cites ({F['lsgold.loci']:,} relocated loci over {F['lsgold.authors']} authors, validated by Collatinus and Whitaker's Words, {F['lsgold.quoted']:,} of them by the form Lewis &amp; Short quotes, CC BY-SA 4.0). <a href="ls-gold/leaderboard.json">JSON</a>.</li>
<li><a class=t href="tools/autocorrect/">Ancient Greek autocorrect</a> — paste a papyrus reading as letters in a row; it proposes word breaks and points out letters that look misread. Runs in your browser; a plausibility check from word counts, not an edition.</li>
<li><a class=t href="first-drafts/terms/">Term index of the drafts</a> — every key term across the drafts and how each rendering gave it.</li>
<li><a class=t href="galen-terms/">Galen Term Explorer</a> — any Galenic word: keyness, LSJ tier, Dilemma headword, punch-list label, contexts, Kühn loci.</li>
<li><a class=t href="terms/">Term Explorer for further authors</a> — Diophantus, John Philoponus, Philodemus.</li>
<li><a class=t href="first-drafts/">The drafts index</a> — all {N_W} works with unit counts and check failures.</li>
<li><a class=t href="https://doi.org/10.5281/zenodo.24146103">The methods note</a> — how the drafts were made and checked, with their limits (preprint, 2026, doi:10.5281/zenodo.24146103).</li>
</ul>
</div></section>

<footer><div class=wrap>Galen First Drafts by William Pepperman, Galen Density Project. Every number on these pages traces to a file in <code>galen-density-map/</code>. Repository: <a href="https://github.com/Montblanctech/Galen">github.com/Montblanctech/Galen</a>. Audit kit: <code>pip install &quot;git+https://github.com/Montblanctech/Galen#subdirectory=audit-kit&quot;</code>. Cite the concept DOI <a href="https://doi.org/10.5281/zenodo.21561962">10.5281/zenodo.21561962</a>, which always resolves to the latest version. Visits are counted with Cloudflare Web Analytics, which sets no cookies and collects no personal data.</div></footer>
</body></html>
"""
    (DOCS / "index.html").write_text(page, encoding="utf-8")

    rows = []
    for slug in slugs:
        w = WORKS[slug]
        n_units, n_words, n_fail = counts(slug)
        rows.append(f'<li><a class=t href="{slug}/">{esc(w["title_eng"])}</a> <span class=sans style="color:var(--muted);font-size:15px">· <em>{esc(w["title_lat"])}</em> · Kühn {esc(w["kuhn_vol"])} {esc(w["kuhn_pages"])} · '
                    f'{n_units} passages, {n_words:,} Greek words, {n_fail} failing two or more checks</span></li>')
    idx = head("Galen First Drafts", "../") + f"""
<header class=hero style="padding:3.2rem 0 2.2rem"><div class=wrap>
<div class=kicker><a href="../" style="text-decoration:none">Galen Density Project</a></div>
<h1 style="font-size:clamp(2rem,4.5vw,3rem)">Galen First Drafts</h1>
<p class=lede>{N_W.capitalize()} works of Galen with no complete published English translation by a scholar that we know of, {N_NONE_W} of them with no complete published translation in any modern language (each work's page names the earlier ones, and the unreviewed machine translations into English that Source Library, sourcelibrary.org, posted during 2026), put into English by two language models and checked by machine. Drafts for reading and for scholars to correct, not translations to quote.</p>
</div></header>
<section><div class=wrap>
<h2 class=vh>The works</h2>
{cards("")}
</div></section>
<section><div class=wrap>
<div class=kicker>Details</div>
<h2>All {N_W}, with their numbers</h2>
<ul class=tools>{"".join(rows)}</ul>
{apart_html()}<p class=warn>A sample read (2026-11-11): 39 passages, three from each work chosen at random, were read against the Greek by a model reader, not a scholar. 35 were faithful, 4 had minor slips (in the two Hippocratic commentaries, e.g. the midday meal given as "the morning meal"), none was seriously wrong. The check marks did not predict the slips. The full record, with the corrections it led to: <a href="https://github.com/Montblanctech/Galen/blob/master/firstdrafts_sample_read_2026-11-11.md">firstdrafts_sample_read_2026-11-11.md</a>.</p>
<p class=warn>The same method on a Latin text, scored against an existing English translation: <a href="../method/">the method on other texts</a>.</p>
<p class=warn>Every key term across the {N_W} works and three of the works listed apart above (all but Simple Drugs), with how each draft rendered it and where the renderings differ between works: <a href="terms/">the term index</a>.</p>
<p class=warn>Author of the drafts series: William Pepperman (Galen Density Project). How the drafts were made and checked: <a href="https://doi.org/10.5281/zenodo.24146103">the methods note</a> (doi:10.5281/zenodo.24146103). Each work carries its own citation line and version. Translation status and sources per work: <code>phase1/README_translation_status.md</code>. Spec: <code>firstdrafts_v0_spec.md</code> (cycle 1), <code>firstdrafts_v02_spec.md</code> (cycles 2 and 3). <a href="https://github.com/Montblanctech/Galen/issues/new?template=first-draft-correction.yml">Report a correction</a>.</p>
</div></section>
<footer><div class=wrap><a href="../">All project pages</a></div></footer>
</body></html>
"""
    (FD / "index.html").write_text(idx, encoding="utf-8")
    method_index()
    print("front page and drafts index written;", total_words, "Greek words;", {"thin": thin, "none": none_, "artifact": art, "total": total})
    sitemap()
    print("phone fixes added to", add_mobile(), "pages")
    print("home links added to", add_home_link(), "pages; labels added to", add_labels(), "pages")
    print("analytics beacon added to", add_beacon(), "pages")
    import share
    n_find = F["findings.items"]
    print("share tags added to", share.apply(N_WORKS, total_words, n_find, NOT_PUBLIC, F), "pages")


# Tests of the method on texts that already have a human English translation (2026-11-12). Kept out of docs/first-drafts/
# so they never count as First Drafts works; numbers read from the outputs.
METHOD_EXAMPLES = [("vitruvius-3", "checks_reference_morgan1914.json", "M. H. Morgan's 1914 translation")]


def method_index() -> str:
    from common import work_config
    d_gal = json.loads((out_dir("comp-per-genera") / "checks.json").read_text(encoding="utf-8"))["summary"]["d_reference_agreement"]["per_rendering"]
    items = []
    for slug, ref_file, ref_name in METHOD_EXAMPLES:
        w = work_config(slug)
        m = json.loads((out_dir(slug) / "units_meta.json").read_text(encoding="utf-8"))
        c = json.loads((out_dir(slug) / "checks.json").read_text(encoding="utf-8"))["summary"]
        d = json.loads((out_dir(slug) / ref_file).read_text(encoding="utf-8"))["per_rendering"]
        n_words = sum(int(u.get("n_tokens", 0)) for u in map(json.loads, (out_dir(slug) / "units.jsonl").read_text(encoding="utf-8").splitlines()))
        items.append(f'<li><a class=t href="{slug}/">{esc(w["author"])}, {esc(w["title_eng"])}</a> <span class=sans style="color:var(--muted);font-size:15px">· <em>{esc(w["title_lat"])}</em> · '
                     f'{m["n_units"]} passages, {n_words:,} Latin words, {(c.get("unit_verdicts") or {}).get("fail", 0)} failing two or more checks · '
                     f'agreement with {esc(ref_name)} on the key terms: {d["A"]["pct"]:.1f}% and {d["B"]["pct"]:.1f}%</span></li>')
    page = (f"<!doctype html><html lang=en><head><meta charset=utf-8><meta name=viewport content='width=device-width,initial-scale=1'>"
            f"<title>The First Drafts method on other texts</title><meta name=description content=\"Tests of the Galen First Drafts method on texts that already have a human English translation, scored against it.\">"
            f"<link rel=stylesheet href=\"../site.css\"></head><body>" + f"""
<header class=hero style="padding:3.2rem 0 2.2rem"><div class=wrap>
<div class=kicker><a href="../" style="text-decoration:none">Galen Density Project</a></div>
<h1 style="font-size:clamp(2rem,4.5vw,3rem)">The method on other texts</h1>
<p class=lede>The pipeline that made Galen First Drafts runs on any Greek or Latin text that has a digital edition and a dictionary. These pages test it on texts that already have a complete human English translation, so the machine drafts can be scored against a person's. They are not new translations.</p>
</div></header>
<section><div class=wrap>
<ul class=tools>{"".join(items)}</ul>
<p class=warn>For comparison, the Galen drafts of <em>Composition of Drugs by Kind</em> agree with their human reference on {d_gal["A"]["pct"]:.1f}% and {d_gal["B"]["pct"]:.1f}% of the key terms. The same two models, the same prompt wording, and the same checks and thresholds are used throughout. How it works, and how to run it on another text: <a href="https://github.com/Montblanctech/Galen/blob/master/galen-density-map/pipeline/firstdrafts/RECIPE.md">RECIPE.md</a>. <a href="https://github.com/Montblanctech/Galen/issues/new?template=first-draft-correction.yml">Report a correction</a>.</p>
</div></section>
<footer><div class=wrap><a href="../">All project pages</a> · <a href="../first-drafts/">Galen First Drafts</a></div></footer>
</body></html>
""")
    (DOCS / "method").mkdir(exist_ok=True)
    (DOCS / "method" / "index.html").write_text(page, encoding="utf-8")
    return page


SITE = "https://montblanctech.github.io/Galen/"
NOT_PUBLIC = {"mw-gold"}  # lab-only page folders, never in the public sitemap (MW-Gold withdrawn 2026-11-10 for rechecking)


def sitemap() -> None:
    """docs/sitemap.xml: every public HTML page, front page and drafts first (2026-11-10, for Search Console)."""
    from datetime import date
    urls = []
    for p in sorted(DOCS.rglob("*.html")):
        rel = p.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in NOT_PUBLIC or rel.startswith("google"):  # Search Console verification file
            continue
        urls.append(SITE + (rel[: -len("index.html")] if rel.endswith("index.html") else rel))
    rank = lambda u: (u != SITE, "/first-drafts/" not in u, u)
    urls = sorted(set(urls), key=rank)
    today = date.today().isoformat()
    body = "".join(f"<url><loc>{esc(u)}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    (DOCS / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + body + "</urlset>\n", encoding="utf-8")
    print("sitemap:", len(urls), "pages")


if __name__ == "__main__":
    main()
