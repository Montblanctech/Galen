"""Build the Galen Reader front page (docs/index.html), the library (docs/first-drafts/index.html) and the method page
(docs/method/index.html), then put the site frame on every other public page and refresh the sitemap, the counter and the
share tags.

2026-11-10: a front page for readers, not only for researchers. Every quotation is copied verbatim from rendering A of a
unit that passed the machine checks (the script refuses a quote it cannot find in a passing unit); every number is read
from the data. Nothing here is model-written.
2026-12-13: check (e), shared doubts (doubts.py). A unit that passes (a)-(c) but where both translators listed the same
source word as unsure now reads "doubt", not "pass". A quote must still come from a unit that passed (a)-(c); its page
names the shared doubts, if any. The scholarly table counts the passages in doubt beside those failing.
2026-12-01: the Galen Reader overhaul (galenreader.com). One frame for every page (chrome.py, assets/gr.css, assets/gr.js),
all seventeen works with a page counted and listed, the four printed volumes shown with their covers. Reader view is the
default; the methods, the checks, the data, the citation and the maker's names sit in Scholarly view.

Usage: python -X utf8 landing.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import chrome as C
from chrome import esc
from common import REPO, WORKS, draft_words, out_dir

DOCS = REPO / "docs"
FD = DOCS / "first-drafts"
GDM_OUT = REPO / "galen-density-map" / "outputs" / "firstdrafts"

# (slug, unit_id, verbatim excerpt of rendering A): the thirteen works of the First Drafts series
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
QUOTE = {s: (u, q) for s, u, q in QUOTES}
# works of the series with no complete translation in any modern language (census + literature check 2026-11-10/11)
NO_COMPLETE_MODERN = {"comp-per-genera", "difficultate-respirationis", "in-hipp-salubri", "purgantium-facultate", "morbi-temporibus", "in-hipp-acut"}
# the works read online only, in library order (the printed ones follow chrome.PRINT_ORDER)
ONLINE_ORDER = ["de-humero", "hirudinibus", "difficultate-respirationis", "de-plenitudine", "adversus-lycum", "in-hipp-acut",
                "in-hipp-salubri", "morbi-temporibus", "purgantium-facultate", "quos-quibus", "adversus-typos", "de-comate"]
N_SERIES = len(QUOTES)
PB = re.compile(r"\s*\[\d+\]\s*")
APART = ["simpl-med", "comp-sec-locos", "de-antidotis", "theriac-pisonem"]   # published in parts or outside the series (2026-11-28/29)


def unit_text(slug: str, uid: str) -> tuple[str, str]:
    d = json.loads((FD / slug / "data.json").read_text(encoding="utf-8"))
    a = {r["unit_id"]: r["translation"] for r in d["renderings"]["A"]}
    u = d["checks"]["units"].get(uid, {})
    verdict = u.get("verdict_without_e", u.get("verdict"))   # passed (a)-(c); a shared doubt is shown on its page
    return PB.sub(" ", a[uid]).replace("  ", " "), verdict


def page_of(slug: str, uid: str) -> str:
    """The file holding a passage: the work page, or the book page of a split work."""
    return next((f.name for f in sorted((FD / slug).glob("book-*.html")) if f'id="{uid}"' in f.read_text(encoding="utf-8")), "")


def checked_quotes() -> None:
    for slug, uid, q in QUOTES:
        text, verdict = unit_text(slug, uid)
        assert q in text, (slug, uid, q[:40])
        assert verdict == "pass", (slug, uid, verdict)


def apart_config(slug: str) -> dict | None:
    here = Path(__file__).resolve().parent / "configs"
    for p in (here / "pages" / f"{slug}.json", here / f"{slug}.json"):
        if p.exists():
            c = json.loads(p.read_text(encoding="utf-8"))
            if c.get("parts"):
                return c
    return None


def apart_notes() -> str:
    """How the works outside the thirteen-work series were made (each drafted in parts, each part its own run)."""
    out = []
    for slug in APART:
        c = apart_config(slug)
        if not (FD / slug / "index.html").exists() or not c:
            continue
        note = ("Drafted in two halves, books 1–5 and 6–11, each checked as its own run; books 6–11 were drafted with a glossary of "
                "Galen's own terms from books 1–5." if slug == "simpl-med" else c.get("apart_note", ""))
        out.append(f'<li><a href="{slug}/">{esc(c["title_eng"])}</a>: {esc(note)}</li>')
    return "<ul>" + "".join(out) + "</ul>" if out else ""


def counts(slug: str) -> tuple[int, int, int]:
    m = json.loads((out_dir(slug) / "units_meta.json").read_text(encoding="utf-8"))
    c = json.loads((out_dir(slug) / "checks.json").read_text(encoding="utf-8")).get("summary", {})
    return m["n_units"], draft_words(slug), (c.get("unit_verdicts") or {}).get("fail", 0)


def meta_line(w: dict) -> str:
    nb = len(w["books"])
    return f'{C.kuhn_label(w)}{f" · {nb} books" if nb > 1 else ""}'


def library(cat: dict, p: str, lib: str) -> str:
    """The two shelves of the library: the works in the printed volumes (with their covers) and the shorter works online."""
    o = [f'<div class=lib-group><h2 data-reveal>In the printed volumes <span class=cap>{len(C.PRINT_ORDER)} works</span></h2><div class=lib>']
    for i, s in enumerate(C.PRINT_ORDER):
        w = cat[s]
        o.append(f'<a class="work has-cover" href="{lib}{s}/" data-reveal style="--d:{i * .05:.2f}s">'
                 f'<img class=inprint src="{p}assets/img/cover-{C.IN_VOL[s]}-sm.webp" alt="" loading=lazy width=300 height=450>'
                 f'<span class="cap vno">Volume {C.ROMAN[C.IN_VOL[s]]}</span><h3>{esc(w["title_eng"])}</h3><div class=lat>{esc(w["title_lat"])}</div>'
                 f'<div class=meta><span>{meta_line(w)}</span><span class=go>Read →</span></div></a>')
    o.append(f'</div></div><div class=lib-group><h2 data-reveal>Shorter works, online <span class=cap>{len(ONLINE_ORDER)} works</span></h2><div class=lib>')
    for i, s in enumerate(ONLINE_ORDER):
        w = cat[s]
        uid, q = QUOTE[s]
        o.append(f'<a class=work href="{lib}{s}/" data-reveal style="--d:{(i % 3) * .06:.2f}s"><h3>{esc(w["title_eng"])}</h3><div class=lat>{esc(w["title_lat"])}</div>'
                 f'<q>{esc(q[0].upper() + q[1:])}{"" if q.endswith(".") else "…"}</q>'
                 f'<div class=meta><span>{meta_line(w)}</span><span class=go>Read →</span></div></a>')
    o.append("</div></div>")
    return "".join(o)


def home(cat: dict, F: dict) -> str:
    n, grc, units = F["site.works"], F["site.greek_words"], F["site.passages"]
    none_, thin, art, total = F["punchlist_v3.no_entry"], F["punchlist_v3.thin_all"], F["punchlist_v3.artifact_suspect"], F["punchlist_v3.total"]
    seg = lambda k, c: f'<div style="width:{100 * k / total:.2f}%;background:{c}" title="{k:,}"></div>'
    o = [C.head("Galen Reader · Galen of Pergamon in English",
                f"{n} works of Galen in English, free to read beside the Greek, and in four printed volumes.", ""),
         C.mast("", "")]
    o.append(f"""<main id=main>
<section class=hero><div class=bg><img src="assets/img/leather.webp" alt=""></div>
<div class="wrap hero-grid"><div class=stagger>
<div class=cap>Galen of Pergamon · AD 129 – c. 216</div>
<h1>The physician of Rome, <em>in plain English.</em></h1>
<p class=lede>{C.NUM_WORDS.get(n, str(n))} of Galen's works on drugs, breathing, fevers, the shoulder, leeches and theriac. Read them here free, beside the Greek, or in four printed volumes.</p>
<div class=btns><a class="btn light" href="first-drafts/">Start reading <span class=arr>→</span></a><a class="btn outline-light" href="#books">The printed volumes</a></div>
<p class=note>These are machine translations, tested by automated checks but not yet reviewed by a scholar.</p>
</div><a class=hero-book href="first-drafts/simpl-med/"><img src="assets/img/cover-1-hero.webp" srcset="assets/img/cover-1-hero-sm.webp 600w, assets/img/cover-1-hero.webp 1200w" sizes="(max-width:700px) 11rem, 22rem" alt="Cover of Volume I: On the Mixtures and Powers of Simple Drugs" width=1200 height=1800 fetchpriority=high></a></div></section>
<div class=figs data-reveal><div><b>{n}</b><span>works</span></div><div><b>{grc:,}</b><span>words of Greek</span></div><div><b>{units:,}</b><span>passages</span></div><div><b>4</b><span>printed volumes</span></div></div>

<section class=sec id=books><div class=wrap>
<div class=sec-head data-reveal><div class=cap>The printed volumes</div><h2>Galen's pharmacy, in four books</h2>
<p>The great drug treatises, set as books to keep: the English, with the Kühn page numbers in the margin. Each volume can also be read here online in full.</p></div>
<div class=shelf>""")
    for i, (v, slugs, title, fmt, blurb) in enumerate(C.VOLS):
        o.append(f'<a class=vol href="first-drafts/{slugs[0]}/" data-reveal style="--d:{i * .08:.2f}s"><div class=book3d><img src="assets/img/cover-{v}.webp" '
                 f'alt="Cover of Volume {C.ROMAN[v]}: {esc(title)}" loading=lazy width=720 height=1080></div>'
                 f'<div class="cap vno">Volume {C.ROMAN[v]}</div><h3>{esc(title)}</h3><p>{esc(blurb)}</p>'
                 f'<div class=fmt><span>{fmt}</span><b>Read online →</b></div></a>')
    uid, q = QUOTE["comp-per-genera"]
    o.append(f"""</div><p class="muted small" style="margin-top:2rem;text-align:center">Coming soon to Amazon in paperback, hardcover and Kindle.</p></div></section>
<section class=band><div class=bg><img src="assets/img/scene-2.webp" alt="" loading=lazy></div><div class=wrap data-reveal>
<blockquote>{esc(q)}</blockquote><cite><a href="first-drafts/comp-per-genera/{page_of("comp-per-genera", uid)}#{uid}">On the Composition of Drugs by Kind · Kühn XIII 369</a></cite>
<p class=small style="margin-top:1.4rem;max-width:34rem;color:color-mix(in srgb,var(--on-leather) 75%,transparent)">Galen wrote this after the fire of AD 192 destroyed his library and his first copy of the book.</p></div></section>

<section class=sec id=library><div class=wrap>
<div class=sec-head data-reveal><div class=cap>The library</div><h2>Every work, free to read</h2><p>Each work reads as a book: the English, with Kühn's page numbers. Put the Greek beside it with one switch.</p></div>
{library(cat, "", "first-drafts/")}
</div></section>

<section class="band about-band" id=galen><div class=bg><img src="assets/img/scene-3.webp" alt="" loading=lazy></div><div class="wrap about">
<div data-reveal><div class=cap>About Galen</div><h2 class=h-about>Gladiators' doctor, emperors' physician</h2>
<p>Galen was born in 129 at Pergamum, a Greek city in what is now Turkey. He studied medicine there and at Smyrna, Corinth and Alexandria, then came home as physician to the gladiators.</p>
<p>In 162 he went to Rome, where his public dissections and his rivalries made him famous. From 169 he served the imperial household of Marcus Aurelius, Commodus and Septimius Severus, and prepared their theriac himself.</p>
<p>He wrote more than any other ancient author whose work survives, and for fifteen hundred years doctors from Baghdad to Padua learned medicine from him.</p>
<ul class=dates><li><b>129</b><span>born at Pergamum</span></li><li><b>162</b><span>arrives in Rome</span></li><li><b>169</b><span>physician to the emperors</span></li><li><b>c.&nbsp;216</b><span>dies</span></li></ul>
</div></div></section>

<section class=sec><div class=wrap><div class=sec-head data-reveal><div class=cap>How to read</div><h2>Three ways into the text</h2></div>
<ol class=steps><li data-reveal><h3>As a book</h3><p>Open any work and read the English straight through. The small numbers are the pages of Kühn's Greek edition, so you can find any passage in the scholarship.</p></li>
<li data-reveal style="--d:.08s"><h3>Beside the Greek</h3><p>Switch on <em>Greek beside</em> and each passage sits next to the Greek it translates.</p></li>
<li data-reveal style="--d:.16s"><h3>As a scholar</h3><p>Switch on <em>Scholarly view</em> for the second translation, the checks on every passage, the method and how to cite.</p></li></ol></div></section>

<section class="sch sch-band sec" id=scholarly><div class=wrap>
<div class=sec-head><span class=sch-tag>Scholarly view</span><h2>How these translations are made</h2>
<p>Galen Reader grew out of the Galen Density Project, which measures how much of Galen's vocabulary the standard Greek dictionaries cover, and uses the gaps to find where a translation needs care. Every number on these pages traces to a file in the project's repository.</p></div>
<div class=sch-grid>
<div class=sch-card><h3>Two translations, three checks</h3><p>The Greek is Kühn's edition (1821–33) as digitised by First1KGreek. Two language models, both Anthropic's, translated every passage separately, with the same instructions, the neighbouring passages for context, and no dictionary or glossary. Each passage is translated back into Greek, the two versions are compared term by term, and a model judge tests the technical terms against Liddell–Scott–Jones. Where both models say they are unsure of the same Greek word, the passage is marked as in doubt and does not pass, however well they agree.</p><p><a href="https://doi.org/{C.METHODS_DOI}">The methods preprint</a> · <a href="first-drafts/#scholarly" data-show-sch>The library, with every work's numbers</a></p></div>
<div class=sch-card><h3>What the checks mean</h3><p>They are automated agreement tests, not a reading of the Greek. A passage that fails stays on the page, marked; a passage that passes has not been checked by a person either, and two models can agree on the same wrong reading. A sample read of 39 passages by a model reader found 35 faithful and 4 with minor slips, which the checks did not predict.</p><p><a href="findings/">What the texts say</a> · <a href="{C.ISSUE_URL}">Report a correction</a></p></div>
<div class=sch-card><h3>Galen's words fall through the dictionary</h3><p>Of {total:,} words distinctive to Galen and thinly glossed, sorted by machine and not yet checked by a person:</p>
<div class=gapbar>{seg(thin, "var(--gold)")}{seg(none_, "var(--ox)")}{seg(art, "var(--rule)")}</div>
<ul class=legend><li><i style="background:var(--gold)"></i><b>{thin:,}</b> with only a thin, one-sense entry</li><li><i style="background:var(--ox)"></i><b>{none_:,}</b> with no entry in the digital LSJ</li><li><i style="background:var(--rule)"></i><b>{art:,}</b> probable software errors, set aside</li></ul>
<p><a href="galen-terms/">Look any word up in the Term Explorer</a></p></div>
<div class=sch-card><h3>Data and tools</h3><ul>
<li><a href="lsj-gold/">LSJ-Gold</a>: Greek lemmatizers on the words LSJ cites ({F['lsjgold.loci']:,} relocated loci over {F['lsjgold.authors']} authors, version {F['lsjgold.version']}, CC BY 4.0)</li>
<li><a href="ls-gold/">LS-Gold</a>: the Latin twin, on the words Lewis &amp; Short cites ({F['lsgold.loci']:,} loci over {F['lsgold.authors']} authors, CC BY-SA 4.0)</li>
<li><a href="galen-terms/">Galen Term Explorer</a> and <a href="terms/">further authors</a>; <a href="first-drafts/terms/">the term index of the translations</a></li>
<li><a href="tools/autocorrect/">Ancient Greek autocorrect</a> for papyrus readings, in the browser</li>
<li><a href="method/">The method on other texts</a>, scored against a human translation</li>
<li><a href="{C.REPO_URL}">Repository and data</a>; audit kit: <code>pip install "git+{C.REPO_URL}#subdirectory=audit-kit"</code></li></ul></div>
<div class="sch-card wide"><h3>Earlier translations</h3><p>Thirteen of these works make up the Galen First Drafts series, chosen because no complete English translation by a scholar was known; {len(NO_COMPLETE_MODERN)} of them have no complete translation in any modern language that we know of. Several of the works also have an unreviewed machine translation into English at Source Library (sourcelibrary.org), posted during 2026. Each work's page names the earlier translations, partial and complete, in its Scholarly view.</p></div>
<div class="sch-card wide"><h3>Cite</h3><div class=cite-box>{C.cite_line(2026)}</div><p style="margin-top:.8rem">Say that it is an unverified machine translation. Each work carries its own citation line and version. Galen Reader is made by William Pepperman (Galen Density Project, Montblanc Tech LLC).</p></div>
</div></div></section>
</main>""")
    o.append(C.foot(""))
    o.append("</body></html>")
    return "\n".join(o)


def library_page(cat: dict, F: dict) -> str:
    p = "../"
    rows = []
    for s in C.PRINT_ORDER + ONLINE_ORDER:
        w = cat[s]
        rows.append(f'<tr><td><a href="{s}/">{esc(w["title_eng"])}</a><br><i>{esc(w["title_lat"])}</i></td><td>{esc(C.kuhn_label(w))}</td>'
                    f'<td>{f"Vol. {C.ROMAN[C.IN_VOL[s]]}" if s in C.IN_VOL else "online"}</td><td class=n>{w["units"]:,}</td><td class=n>{w["grc"]:,}</td><td class=n>{w["fail"]}</td><td class=n>{w.get("doubt", 0)}</td></tr>')
    o = [C.head("The library · Galen Reader", f"All {F['site.works']} works of Galen on Galen Reader, free to read in English beside the Greek.", p),
         C.mast(p, "lib"),
         f"""<main id=main>
<header class="whead plain slim"><div class=wrap><div><nav class=crumbs aria-label=Breadcrumb><a href="../">Galen Reader</a> › Library</nav><div class=cap>The library</div>
<h1>Every work, free to read</h1><p class=lede>{C.NUM_WORDS.get(F['site.works'], F['site.works'])} works of Galen in English, {F['site.passages']:,} passages in all. Each reads as a book, with Kühn's page numbers; put the Greek beside it with one switch.</p>
<p class="notice rd" style="text-align:left;margin:1.2rem 0 0;padding:0;border:0">Machine translations, not yet checked by a scholar. <a href="#scholarly" data-show-sch>How they are made</a></p></div></div></header>
<section class=sec style="padding-top:1rem"><div class=wrap>{library(cat, p, "")}</div></section>
<section class="sch sch-band sec" id=scholarly><div class=wrap>
<div class=sec-head><span class=sch-tag>Scholarly view</span><h2>The works, with their numbers</h2>
<p>Passages, Greek words, the passages that failed two or more of the three machine checks, and the passages in doubt (both translators unsure of the same Greek word), for every work. Each work's page gives its edition, its earlier translations, both renderings, the checks and its citation line.</p></div>
<div class=tablewrap><table class=nums><thead><tr><th>Work</th><th>Kühn</th><th>Print</th><th class=n>Passages</th><th class=n>Greek words</th><th class=n>Failing ≥2 checks</th><th class=n>In doubt</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<div class=sch-grid style="margin-top:2.5rem">
<div class=sch-card><h3>The series and the works apart</h3><p>Thirteen of the works form the Galen First Drafts series (concept DOI <a href="https://doi.org/{C.CONCEPT_DOI}">{C.CONCEPT_DOI}</a>). The others were drafted in parts, each part checked as its own run:</p>{apart_notes()}</div>
<div class=sch-card><h3>A sample read</h3><p>On 2026-11-11, 39 passages, three from each work of the series chosen at random, were read against the Greek by a model reader, not a scholar. 35 were faithful, 4 had minor slips (in the two Hippocratic commentaries, e.g. the midday meal given as "the morning meal"), none was seriously wrong. The check marks did not predict the slips. <a href="{C.REPO_URL}/blob/master/firstdrafts_sample_read_2026-11-11.md">The full record</a>.</p></div>
<div class=sch-card><h3>Terms and method</h3><ul><li><a href="terms/">The term index</a>: every key term and how each rendering gave it</li><li><a href="../method/">The method on other texts</a>, scored against a human translation</li><li><a href="https://doi.org/{C.METHODS_DOI}">The methods preprint</a></li><li>Specs: <code>firstdrafts_v0_spec.md</code> (cycle 1), <code>firstdrafts_v02_spec.md</code> (cycles 2 and 3), <code>firstdrafts_v04_doubt_note.md</code> (shared doubts, 2026-12-13); status per work: <code>phase1/README_translation_status.md</code></li></ul></div>
<div class="sch-card wide"><h3>Cite</h3><div class=cite-box>{C.cite_line(2026)}</div><p style="margin-top:.8rem">The English is machine translation by two Anthropic language models and has not been edited by a person. Prepared and published by William Pepperman (Galen Density Project, Montblanc Tech LLC). <a href="{C.ISSUE_URL}">Report a correction</a>.</p></div>
</div></div></section>
</main>""", C.foot(p), "</body></html>"]
    return "\n".join(o)


# Cloudflare Web Analytics (cookieless, no personal data). The token is the public site tag that every visitor's browser
# sees; it is not a secret.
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


def _public_pages():
    for f in DOCS.rglob("*.html"):
        rel = f.relative_to(DOCS).as_posix()
        if rel.split("/")[0] in NOT_PUBLIC or rel.startswith("google") or rel == "index.html":
            continue
        yield f, rel


# the pages other generators write, with the banner title each gets inside the site frame
FRAMED = {
    "findings/index.html": ("What the texts say", "From the translations"),
    "galen-terms/index.html": ("Galen Term Explorer", "Galen Density Project"),
    "terms/index.html": ("Term Explorer: further authors", "Galen Density Project"),
    "terms/tlg1595/index.html": ("Philodemus: Term Explorer", "Galen Density Project"),
    "terms/tlg2039/index.html": ("Diophantus: Term Explorer", "Galen Density Project"),
    "terms/tlg4015/index.html": ("John Philoponus: Term Explorer", "Galen Density Project"),
    "lsj-gold/index.html": ("LSJ-Gold leaderboard", "Galen Density Project"),
    "lsj-gold/coverage.html": ("LSJ-Gold: coverage map", "Galen Density Project"),
    "lsj-gold/failures.html": ("LSJ-Gold: failure catalogue", "Galen Density Project"),
    "ls-gold/index.html": ("LS-Gold leaderboard", "Galen Density Project"),
    "tools/autocorrect/index.html": ("Ancient Greek autocorrect", "Galen Density Project"),
    "first-drafts/terms/index.html": ("Term index of the translations", "The library"),
}


def frame_others() -> int:
    """The site frame (masthead, banner, footer, gr.css) on the pages other generators write. Idempotent."""
    n = 0
    for rel, (title, cap) in FRAMED.items():
        f = DOCS / rel
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        new = C.frame_page(t, C.prefix_for(f), title, cap)
        if new != t:
            f.write_text(new, encoding="utf-8")
            n += 1
    return n


def add_labels() -> int:
    """Search boxes with no label (the Term Explorer pages): give each an aria-label (2026-11-13 site audit). Idempotent."""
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
    # every headline number comes from facts.json, recomputed here from the data (pipeline/facts.py, 2026-11-11)
    sys.path.insert(0, str(REPO / "galen-density-map" / "pipeline"))
    import facts as FX
    FX.build()
    F = {k: f["value"] for k, f in FX.load().items()}
    assert F["first_drafts.works"] == N_SERIES, f"{F['first_drafts.works']} works in the series but {N_SERIES} QUOTES rows: add or drop one"
    assert F["first_drafts.greek_words"] == sum(counts(s)[1] for s, _, _ in QUOTES), "facts.json and the per-work counts disagree"
    cat = C.catalog()
    assert set(cat) == set(C.PRINT_ORDER) | set(ONLINE_ORDER), f"works with a page but no shelf: {set(cat) ^ (set(C.PRINT_ORDER) | set(ONLINE_ORDER))}"
    assert F["site.works"] == len(cat) and F["site.greek_words"] == sum(w["grc"] for w in cat.values())
    checked_quotes()
    old_css = DOCS / "site.css"
    (DOCS / "index.html").write_text(home(cat, F), encoding="utf-8")
    (FD / "index.html").write_text(library_page(cat, F), encoding="utf-8")
    method_index()
    print("front page, library and method page written:", F["site.works"], "works,", F["site.greek_words"], "Greek words,", F["site.passages"], "passages")
    print("site frame put on", frame_others(), "pages")
    if old_css.exists() and not any("site.css" in f.read_text(encoding="utf-8") for f in DOCS.rglob("*.html")):
        old_css.unlink()
        print("old site.css removed (no page links it)")
    sitemap()
    print("labels added to", add_labels(), "pages")
    print("analytics beacon added to", add_beacon(), "pages")
    import share
    print("share tags added to", share.apply(F["site.works"], F["site.greek_words"], F["findings.items"], NOT_PUBLIC, F), "pages")


# Tests of the method on texts that already have a human English translation (2026-11-12). Kept out of docs/first-drafts/
# so they never count among the works; numbers read from the outputs.
METHOD_EXAMPLES = [("vitruvius-3", "checks_reference_morgan1914.json", "M. H. Morgan's 1914 translation")]


def method_index() -> str:
    from common import work_config
    d_gal = json.loads((out_dir("comp-per-genera") / "checks.json").read_text(encoding="utf-8"))["summary"]["d_reference_agreement"]["per_rendering"]
    p = "../"
    items = []
    for slug, ref_file, ref_name in METHOD_EXAMPLES:
        w = work_config(slug)
        m = json.loads((out_dir(slug) / "units_meta.json").read_text(encoding="utf-8"))
        c = json.loads((out_dir(slug) / "checks.json").read_text(encoding="utf-8"))["summary"]
        d = json.loads((out_dir(slug) / ref_file).read_text(encoding="utf-8"))["per_rendering"]
        n_words = sum(int(u.get("n_tokens", 0)) for u in map(json.loads, (out_dir(slug) / "units.jsonl").read_text(encoding="utf-8").splitlines()))
        items.append(f'<a class=work href="{slug}/"><h3>{esc(w["author"])}, {esc(w["title_eng"])}</h3><div class=lat>{esc(w["title_lat"])}</div>'
                     f'<p class=small>{m["n_units"]} passages, {n_words:,} Latin words, {(c.get("unit_verdicts") or {}).get("fail", 0)} failing two or more checks. '
                     f'Agreement with {esc(ref_name)} on the key terms: {d["A"]["pct"]:.1f}% and {d["B"]["pct"]:.1f}%.</p>'
                     f'<div class=meta><span>{m["n_units"]} passages</span><span class=go>Read →</span></div></a>')
    page = "\n".join([
        C.head("The method on other texts · Galen Reader", "Tests of the Galen Reader translation method on texts that already have a human English translation, scored against it.", p),
        C.mast(p),
        f"""<main id=main>
<header class="whead plain slim"><div class=wrap><div><nav class=crumbs aria-label=Breadcrumb><a href="../">Galen Reader</a> › The method on other texts</nav><div class=cap>The method</div>
<h1>The method on other texts</h1><p class=lede>The pipeline behind these translations runs on any Greek or Latin text with a digital edition and a dictionary. Here it is tested on texts that already have a complete human English translation, so the machine's English can be scored against a person's. These are not new translations.</p></div></div></header>
<section class=sec style="padding-top:1rem"><div class=wrap><h2 class=vh>Texts tested</h2><div class=lib>{"".join(items)}</div>
<p class="muted small" style="max-width:44rem;margin-top:2rem">For comparison, the Galen translations of <em>Composition of Drugs by Kind</em> agree with their human reference on {d_gal["A"]["pct"]:.1f}% and {d_gal["B"]["pct"]:.1f}% of the key terms. The same two models, the same prompt wording, and the same checks and thresholds are used throughout. How it works, and how to run it on another text: <a href="{C.REPO_URL}/blob/master/galen-density-map/pipeline/firstdrafts/RECIPE.md">RECIPE.md</a>. <a href="{C.ISSUE_URL}">Report a correction</a>.</p>
</div></section></main>""",
        C.foot(p), "</body></html>"])
    (DOCS / "method").mkdir(exist_ok=True)
    (DOCS / "method" / "index.html").write_text(page, encoding="utf-8")
    return page


SITE = C.SITE
NOT_PUBLIC = {"mw-gold", "_mock"}  # lab-only page folders, never in the public sitemap (MW-Gold withdrawn 2026-11-10 for rechecking)


def sitemap() -> None:
    """docs/sitemap.xml: every public HTML page, front page and library first (2026-11-10, for Search Console)."""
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
