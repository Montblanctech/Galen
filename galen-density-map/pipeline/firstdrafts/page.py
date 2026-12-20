"""Galen First Drafts v0, stage 5: one static page per work (spec: firstdrafts_v0_spec.md).

Reads outputs/firstdrafts/<slug>/ (units.jsonl, renderings_*.jsonl, alignment.json, term_table.csv,
checks.json, units_meta.json, align_meta.json) and writes docs/first-drafts/<slug>/index.html plus
docs/first-drafts/<slug>/data.json (the same data for reuse) and docs/first-drafts/index.html.
Greek beside both English renderings, page markers kept, target terms highlighted (green = the two
renderings agree, red = they differ), term table per unit, difficulty from the density map, the three
check marks and the unit verdict, the banner, and a link to the issue template. No model involved.

2026-11-12: a work that is not in common.WORKS is read from configs/<slug>.json (common.work_config); its titles,
citation labels, source language and dictionary links come from the config (page_text). A Galen page is unchanged.
  --dest DIR          write the pages under DIR instead of docs/first-drafts (the landing page is then not rebuilt)
  --build-date DATE   the date printed on the page (default today), for reproducing a published page
"""
from __future__ import annotations

import argparse
import csv
import html
import json
import re
import sys
from collections import Counter
from pathlib import Path
from datetime import date

import chrome as C
import desk as DESK
import latin as LATIN
from common import LANG, LEXICA, REPO, WORKS, draft_words, marker_re, out_dir, read_jsonl, work_config

RENDERINGS = {"A": "fable-5-1", "B": "opus-5-5"}
ISSUE_URL = "https://github.com/Montblanctech/Galen/issues/new?template=first-draft-correction.yml"
MARK = re.compile(r"\[(\d+)\]")


def esc(s: str) -> str:
    return html.escape(s or "", quote=False)


def mark_pages(s: str, mark=MARK, label: str = "Kühn page") -> str:
    return mark.sub(r'<span class=pb title="' + label + r'">\1</span>', esc(s))


def highlight(text: str, spans: list[tuple[str, str, str]], mark=MARK, label: str = "Kühn page") -> str:
    """Wrap the first not-yet-used case-insensitive occurrence of each phrase; spans = (phrase, css_class, title).
    Positions are found in the escaped plain text first and assembled afterwards, so a mark can never land
    inside another mark's attributes."""
    base = esc(text)
    taken: list[tuple[int, int, str, str]] = []
    for phrase, cls, title in spans:
        p = esc(phrase.strip())
        if not p or len(p) < 2:
            continue
        for m in re.finditer(re.escape(p), base, flags=re.I):
            if all(m.end() <= a or m.start() >= b for a, b, _, _ in taken):
                taken.append((m.start(), m.end(), cls, title))
                break
    taken.sort()
    out, pos = [], 0
    for a, b, cls, title in taken:
        out.append(base[pos:a])
        out.append(f'<mark class="{cls}" title="{esc(title).replace(chr(34), "&quot;")}">{base[a:b]}</mark>')
        pos = b
    out.append(base[pos:])
    return mark.sub(r'<span class=pb title="' + label + r'">\1</span>', "".join(out))


SPLIT_OVER = 120  # units; above this a work is published one page per book


def clean_headword(h: str) -> str:
    """LSJ headword for display and Logeion links (2026-11-11): drop the quantity marks ^ and _ the Perseus XML writes,
    and rebuild capitals the XML writes as a detached breathing/accent before a lower-case letter (ʼαδρίας -> Ἀδρίας,
    ʼ ́αμμων -> Ἄμμων, ʽροδιακός -> Ῥοδιακός)."""
    import unicodedata
    h = (h or "").replace("^", "").replace("_", "").strip()
    marks = {"ʼ": "̓", "’": "̓", "ʽ": "̔", "᾽": "̓", "῾": "̔"}
    lead, i = "", 0
    while i < len(h) and (h[i] in marks or h[i] in " ́̀͂̓̔"):
        lead += marks.get(h[i], h[i] if h[i] != " " else "")
        i += 1
    if lead and i < len(h):
        return unicodedata.normalize("NFC", h[i].upper() + lead + h[i + 1:])
    return unicodedata.normalize("NFC", h)


CYRILLIC_LOOKALIKES = str.maketrans("аеорсухіјѕАЕОРСУХІЈЅ", "aeopcyxijsAEOPCYXIJS")


def link_headword(h: str) -> str:
    """A Lewis & Short headword for a dictionary link: quantity marks and the prefix hyphen off (com-mŏdŭlātĭo -> commodulatio)."""
    import unicodedata
    h = unicodedata.normalize("NFD", (h or "").replace("^", "").replace("_", "").replace("-", "").strip())
    h = h.translate(CYRILLIC_LOOKALIKES)  # Perseus L&S has Cyrillic letters in a few headwords (hexastўlos); after NFD, so ў = у + breve is caught
    return unicodedata.normalize("NFC", "".join(c for c in h if not unicodedata.combining(c)))


def page_text(w: dict, galen: bool) -> dict:
    """Every work-specific phrase of the page. The Galen values are the cycle 1-4 page text, unchanged."""
    if galen:
        return {"author": "Galen", "adj": "Greek", "lat_line": f"{w['title_lat']} · Kühn {w['kuhn_vol']} {w['kuhn_pages']}",
                "cite_tail": f"Kühn {w['kuhn_vol']} {w['kuhn_pages']}", "markers": "The small grey numbers are the pages of Kühn's Greek edition.",
                "col": "Greek (Kühn)", "label": "Kühn page", "lex": LEXICA["lsj"], "lemma_th": "Dilemma lemma", "tagger": "odyCy",
                "uncertain_key": "uncertain_greek", "difficulty": "punch-list density per 100 tokens from the terminology density map",
                "credit": "Greek text CC BY-SA 4.0 (First1KGreek / Open Greek and Latin).", "series": "Galen First Drafts", "tier_prefix": "punch",
                "doi": "concept DOI 10.5281/zenodo.21561962"}
    L, lx = LANG[w["lang"]], LEXICA[w["lexicon"]["name"]]
    return {"author": w["author"], "adj": L["adj"], "lat_line": f"{w['title_lat']} · {w['citation']}", "cite_tail": w["citation"],
            "markers": f"The small grey numbers are the {w.get('marker_label', 'section')}s of {w['edition_desc']}.",
            "col": f"{L['adj']} ({w.get('edition_short', w['edition_desc'])})", "label": w.get("marker_label", "section"), "lex": lx,
            "lemma_th": f"{lx['short']} lemma", "tagger": {"latincy": "LatinCy", "odycy_precomputed": "odyCy"}.get(w["tagger"]["name"], w["tagger"]["name"]),
            "uncertain_key": L["uncertain_key"],
            "difficulty": f"density per 100 tokens of words outside the reference frequency list that {lx['short']} covers with at most one sense or not at all",
            "credit": w.get("text_credit", ""), "series": "First Drafts", "tier_prefix": "lex",
            "doi": f"DOI {w['doi']}" if w.get("doi") else "DOI not yet assigned"}


def parts_config(slug: str) -> dict | None:
    """A Galen work published in parts (2026-11-28, Simple Drugs 1-5 and 6-11): configs/<slug>.json with a "parts" list.
    Each part keeps its own output folder, checks and judge run; the page puts them together. None for any other work.
    2026-11-29: a Galen work outside the series with its own stage config of the same slug (Composition by Place, On Antidotes,
    On Theriac to Piso) has a one-part page config in configs/pages/<slug>.json, so it gets the Galen page and the flags line."""
    here = Path(__file__).resolve().parent / "configs"
    p = here / "pages" / f"{slug}.json"
    if not p.exists():
        p = here / f"{slug}.json"
    if slug in WORKS or not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    return d if d.get("parts") else None


DATA_URL = "https://github.com/Montblanctech/Galen/tree/master/galen-density-map/outputs/firstdrafts/"


def meth_html(w: dict, T: dict, slug: str, built, P: dict | None) -> str:
    """The scholar view's methods line. A work in parts names each part's prompt and links each part's folder."""
    terms = (f"Terms: <mark class=agree>green</mark> = both renderings agree on the term (after normalisation), <mark class=differ>red</mark> = they differ, "
             f"<mark class=one>grey</mark> = one rendering reported. Hover a mark for the {T['adj']} lemma and the other rendering. ")
    if not P:
        return (f"<p class=\"small meth\">{T['adj']}: {esc(w['source_note'])}. Rendering A: <code>claude-fable-5-1</code>; rendering B: <code>claude-opus-5-5</code>; "
                f"same neutral prompt, no glossary, fresh context, built {built.isoformat()}. Method, numbers and what the checks cannot catch: "
                f"<a href=\"{DATA_URL}{slug}\">README and data</a>; pre-registered thresholds: <code>{esc(w.get('spec', 'firstdrafts_v0_spec.md'))}</code>. "
                f"{terms}Unit difficulty = {T['difficulty']} (tercile within this work).</p>")
    one = len(P["parts"]) == 1
    runs = " ".join(f"{'' if one else 'Books ' + esc(ps['books']) + ': '}{esc(ps['prompt'][0].upper() + ps['prompt'][1:] if one else ps['prompt'])}; "
                    f"README and data: <a href=\"{DATA_URL}{esc(ps['slug'])}\">{esc(ps['slug'])}</a>." for ps in P["parts"])
    split = "" if one else "The two halves were drafted and checked as separate runs, each with its own judge draw and its own numbers. "
    return (f"<p class=\"small meth\">{T['adj']}: {esc(w['source_note'])}. Rendering A: <code>claude-fable-5-1</code>; rendering B: <code>claude-opus-5-5</code>, "
            f"built {built.isoformat()}. {split}{runs} "
            f"Pre-registered thresholds: <code>{esc(w.get('spec', 'firstdrafts_v02_spec.md'))}</code> with the judge of <code>firstdrafts_v03_judge_note.md</code>. "
            f"{terms}Unit difficulty = {T['difficulty']} (tercile within {'this work' if one else 'each half'}).</p>")


FLAG_NOTE = "places for a reader to look, not confirmed errors"
FLAG_CSS = """.flags{font:13px/1.45 system-ui,"Segoe UI",sans-serif;color:#7a4a00;margin:.35rem 0 0} .flags.none{color:#777} details.fl ul{margin:.2rem 0;padding-left:1.2rem;font-size:.86em} details.fl li{margin:.25rem 0} details.fl .deskdraft{margin:.3rem 0 .4rem;font-size:.92em}
body.read .flags{max-width:38rem;margin:-.6rem auto 1.1rem;color:#8a6a3a} body.read .flags.none{display:none}
@media(prefers-color-scheme:dark){body.read .flags{color:#d2b07a}}
"""


NAME_KIND = {"intruder": "named in the English only", "missing": "named in the Greek only"}


def flag_kind(i: dict) -> str:
    k = i["kind"]
    return NAME_KIND.get(k, k) if i["check"] in ("drug names", "body parts") else k


def flag_value(v) -> str:
    s = str(v)
    return f"the name of the drug of entry {s[3:]}" if s.startswith("sd:") else s


def flags_html(fl: list[tuple[str, dict]], src_lang: str) -> str:
    """The flags line of one passage: the fidelity checks (numbers, negation, more/less) and the names checks (drug names,
    body parts) on each rendering, sentence pair by sentence pair. They point at places to read against the Greek."""
    if not fl:
        return f'<div class="flags none">Flags ({FLAG_NOTE}): none raised.</div>'
    per = {t: Counter(f"{i['check']} {flag_kind(i)}" for tt_, i in fl if tt_ == t) for t in ("A", "B")}
    line = "; ".join(f"{t}: " + ", ".join(f"{k} {n}" if n > 1 else k for k, n in sorted(c.items())) for t, c in per.items() if c)
    items = []
    for t, i in fl:
        vals = ", ".join(flag_value(v) for v in (i.get("values") or []))
        pair = ""
        if i.get("greek") or i.get("english"):
            pair = f'<br><span lang={src_lang}>{esc(i.get("greek", ""))}</span><br>{esc(i.get("english", ""))}'
        items.append(f"<li><b>{t}</b> · {esc(i['check'])}: {esc(flag_kind(i))}{' (' + esc(vals) + ')' if vals else ''}{pair}</li>")
    return (f'<div class=flags>Flags ({FLAG_NOTE}): {esc(line)}</div>'
            f"<details class=fl><summary>Flagged sentences ({len(fl)})</summary><ul>{''.join(items)}</ul></details>")


# Opening headings whose book number the drafts misread (see main(); 2026-12-15): (work, rendering, unit) -> (wrong, right).
BOOK_HEAD_FIX = {
    ("comp-per-genera", "A", "K13.946"): ("KIND, BOOK 8.", "KIND, BOOK 7."),
    ("comp-per-genera", "B", "K13.859"): ("KIND, BOOK VII.", "KIND, BOOK VI."),
    ("comp-per-genera", "B", "K13.946"): ("KIND, BOOK VIII.", "KIND, BOOK VII."),
    ("comp-sec-locos", "A", "K12.894"): ("PLACE, BOOK 7.", "PLACE, BOOK 6."),
    ("comp-sec-locos", "A", "K13.116"): ("PLACE, BOOK IX.", "PLACE, BOOK VIII."),
    ("comp-sec-locos", "B", "K12.894"): ("PLACES, BOOK VII.", "PLACES, BOOK VI."),
    ("comp-sec-locos", "B", "K13.1"): ("PLACE, BOOK VIII.", "PLACE, BOOK VII."),
    ("comp-sec-locos", "B", "K13.116"): ("PLACES, BOOK IX.", "PLACES, BOOK VIII."),
    ("comp-sec-locos", "B", "K13.228"): ("PLACE, BOOK X.", "PLACE, BOOK IX."),
    ("simpl-med-6-11", "A", "Simp.7.pr"): ("DRUGS, BOOK 8.", "DRUGS, BOOK 7."),
    ("simpl-med-6-11", "A", "Simp.8.pr"): ("DRUGS, BOOK 9.", "DRUGS, BOOK 8."),
    ("simpl-med-6-11", "B", "Simp.6.pr"): ("Drugs, Book Ζ [Seven].", "Drugs, Book 6."),
    ("simpl-med-6-11", "B", "Simp.7.pr"): ("DRUGS, BOOK VIII.", "DRUGS, BOOK VII."),
    ("simpl-med-6-11", "B", "Simp.8.pr"): ("DRUGS, BOOK IX.", "DRUGS, BOOK VIII."),
    ("simpl-med-6-11", "B", "Simp.9.pr"): ("DRUGS, BOOK X.", "DRUGS, BOOK IX."),
    ("simpl-med-6-11", "B", "Simp.11.pr"): ("DRUGS, BOOK 30 [Λ].", "DRUGS, BOOK 11."),
}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="adversus-lycum")
    ap.add_argument("--dest", default=None, help="root for the pages (default docs/first-drafts); the landing page is rebuilt only for the default")
    ap.add_argument("--build-date", default=None, help="YYYY-MM-DD printed on the page (default today)")
    a = ap.parse_args()
    slug = a.work
    P = parts_config(slug)
    W = {**P, "galen": True, "lang": "grc"} if P else work_config(slug)
    galen = W["galen"]
    w = P if P else (WORKS[slug] if galen else W)
    T = page_text(w, galen)
    if P:
        T.update(P.get("page_text", {}))
    mk = MARK if galen else re.compile(marker_re(W))
    built = date.fromisoformat(a.build_date) if a.build_date else date.today()
    root = Path(a.dest).resolve() if a.dest else REPO / "docs" / "first-drafts"
    part_of: dict[str, dict] = {}   # unit id -> its part (a work in parts only)
    flags: dict[str, list[tuple[str, dict]]] = {}
    latin_flags: dict[str, list[dict]] = {}   # check (f), latin.py: per unit, the places the Kühn's-Latin check raised
    desk_notes: dict[str, dict] = {}          # desk.py: per unit, the desk draft and the notes it left
    if P:
        units, rend, tt, cku, psum, n_targets = [], {t: {} for t in RENDERINGS}, [], {}, [], 0
        for ps in P["parts"]:
            po = out_dir(ps["slug"])
            pw = work_config(ps["slug"])
            ps = {**ps, "mk": re.compile(marker_re(pw))}
            us = read_jsonl(po / "units.jsonl")
            units += us
            for u in us:
                part_of[u["unit_id"]] = ps
            for t, s_ in RENDERINGS.items():
                rend[t].update({r["unit_id"]: r for r in read_jsonl(po / f"renderings_{s_}.jsonl")})
            tt += list(csv.DictReader((po / "term_table.csv").open(encoding="utf-8")))
            pck = json.loads((po / "checks.json").read_text(encoding="utf-8"))
            cku.update(pck["units"])
            latin_flags.update(LATIN.load(po))
            desk_notes.update(DESK.load(po))
            pm = json.loads((po / "units_meta.json").read_text(encoding="utf-8"))
            n_targets += pm.get("n_targets", 0)
            psum.append((ps, pck.get("summary", {}), pm, us))
            for t in ("A", "B"):
                for f in ("fidelity", "names"):
                    fp = po / f"{f}_{t}.json"
                    for i in (json.loads(fp.read_text(encoding="utf-8"))["items"] if fp.exists() else []):
                        flags.setdefault(i["unit_id"], []).append((t, i))
        checks = {"units": cku, "summary": {}, "parts": {ps["slug"]: sm for ps, sm, _, _ in psum}}
        meta = {"n_targets": n_targets}
    else:
        out = out_dir(slug)
        latin_flags.update(LATIN.load(out))
        desk_notes.update(DESK.load(out))
        units = read_jsonl(out / "units.jsonl")
        rend = {t: {r["unit_id"]: r for r in read_jsonl(out / f"renderings_{s}.jsonl")} for t, s in RENDERINGS.items()}
    # A Kühn page marker whose number the TEI lacks comes out as "[None]" (in-hipp-salubri K15.178); it marks nothing,
    # so it is dropped from the Greek and the renderings on the page (2026-11-11). The unit files are unchanged.
    for u in units:
        u["greek"] = u["greek"].replace("[None] ", "").replace("[None]", "")
    for t in rend:
        for r in rend[t].values():
            resp = r.get("response") or {}
            if isinstance(resp.get("translation"), str):
                resp["translation"] = resp["translation"].replace("[None] ", "").replace("[None]", "")
    # Book numbers in the drafts' opening headings (2026-12-15). The Greek heads these books with a letter counted
    # as its place in the alphabet (BIBLION Z for book 6, H for 7, ... K for 10, L for 11), and the drafts read some
    # of those letters as Greek numerals (Z = 7, H = 8, ... L = 30), so their heading names the wrong book. The page
    # shows the book the unit is from; the rest of the rendering and the unit files are unchanged. Each fix names the
    # exact wrong heading, so a fresh draft that no longer has it is left alone.
    for (wslug, t, uid), (bad, good) in BOOK_HEAD_FIX.items():
        r = rend.get(t, {}).get(uid)
        if r is None or (part_of.get(uid, {}).get("slug") if P else slug) != wslug:
            continue
        resp = r.get("response") or {}
        tr = resp.get("translation")
        if isinstance(tr, str) and bad in tr[:200]:
            resp["translation"] = tr.replace(bad, good, 1)
    if not P:
        tt = list(csv.DictReader((out / "term_table.csv").open(encoding="utf-8")))
        checks = json.loads((out / "checks.json").read_text(encoding="utf-8")) if (out / "checks.json").exists() else {"units": {}, "summary": {}}
        meta = json.loads((out / "units_meta.json").read_text(encoding="utf-8"))
    by_unit: dict[str, list[dict]] = {}
    for r in tt:
        by_unit.setdefault(r["unit_id"], []).append(r)
    s = checks.get("summary", {})

    def mark(v: str) -> str:
        cls = {"pass": "ok", "fail": "bad", "n/a": "na", "not_run": "na", "missing": "na", "judge_failed_gate": "na", "mixed": "mixed", "insufficient": "na", "doubt": "mixed"}.get(v, "na")
        return f'<span class="chk {cls}" title="{esc(v)}">{esc(v)}</span>'

    # the original-language column is marked as such, so a screen reader reads it with the right voice (2026-11-13 audit)
    src_lang = {"grc": "grc", "lat": "la"}.get(W.get("lang", "grc"), "grc")
    parts = []
    # every page carries its own description (2026-11-13 site audit: the Galen pages had none, so search results and
    # link previews fell back to a generic line); a work config may give its own
    desc = w.get("description") or (f"{T['author']}, {w['title_eng']} ({w['title_lat']}): a machine first draft in English with the {T['adj']} beside it, "
                                     f"two independent renderings and the machine checks. Unverified; for reading and correcting.")
    # the page frame is chrome.py's (Galen Reader, 2026-12-01): reader view by default, Scholarly view for the apparatus
    pre = C.prefix_for(root / slug / "index.html")
    vol = C.IN_VOL.get(slug) if galen else None
    app = [f"""<p>{''.join(esc(x) + ' ' for x in (w.get('claim'), w.get('prior_translations')) if x)}The reading text is rendering A, made by a language model and not yet checked by a scholar. {esc(T['markers'])} In Scholarly view each passage shows the {T['adj']}, both renderings, the term marks and the checks; passages with a red rule failed the machine checks. Those checks are automated agreement tests, not a reading of the {T['adj']}, so a passage without the rule is not checked either. Words in square brackets were supplied by the model for the sense; {T['adj']} in parentheses gives the original word; any remark about a doubtful or corrupt reading is the model's, not a scholar's.</p>
<p class=st><b>{esc(T['author'])}, <em>{esc(w['title_lat'])}</em> ({esc(w['title_eng'])}), {esc(T['cite_tail'])}</b></p>
{meth_html(w, T, slug, built, P)}
"""]
    # summary table
    app.append(f"<table class=sum><tr>{'<th>books</th>' if P else ''}<th>units</th><th>{T['adj']} words</th><th>targets</th><th>(a) back-translation pass</th><th>(b) A/B agreement pass</th><th>(c) {T['lex']['short']} judge pass</th><th>units failing ≥2 checks</th><th>units in doubt (e)</th>{'<th>flags A / B</th>' if P else ''}</tr>")
    def rs(k, s=s):
        v = s.get(k) or {}
        return f"{v.get('pass', '–')}/{(v.get('pass') or 0) + (v.get('fail') or 0)}" if v else "not run"
    def sum_row(s, us, n_t, lead="", gate=None, tail=""):
        g = gate if gate else (' · judge gate ' + str((s.get('c_gate') or {}).get('correct')) + '/' + str((s.get('c_gate') or {}).get('controls')) if s.get('c_gate') else '')
        return (f"<tr>{lead}<td>{len(us)}</td><td>{sum(int(u.get('n_tokens', 0)) for u in us)}</td><td>{n_t}</td><td>{rs('a', s)}</td><td>{rs('b', s)} (term level {(s.get('b_term_level') or {}).get('pct', '–')}%)</td>"
                f"<td>{rs('c', s)}{g}</td><td>{(s.get('unit_verdicts') or {}).get('fail', 0)}</td><td>{(s.get('unit_verdicts') or {}).get('doubt', 0)}</td>{tail}</tr>")
    if P:
        for ps, ss, pm, us in psum:
            ids = {u["unit_id"] for u in us}
            nf = {t: sum(1 for k, v in flags.items() if k in ids for tt_, _ in v if tt_ == t) for t in ("A", "B")}
            app.append(sum_row(ss, us, pm.get("n_targets", ""), f"<td>{esc(ps['books'])}</td>", f" · {esc(ps['gate'])}", f"<td>{nf['A']} / {nf['B']}</td>"))
        app.append("</table>")
    else:
        app.append(sum_row(s, units, meta.get('n_targets', '')) + "</table>")
    app.append(f"<p class=\"small meth\">Check (a): the English back-translated into {T['adj']} by a third model shares at least half of the unit's term lemmas with the source. Check (b): the two renderings agree on at least 70% of the unit's target terms. Check (c): a model judge, salted with 10 planted errors and 10 anchors it had to get right, finds at least 80% of the term renderings within the {T['lex']['short']} entry's senses, with at most 2 outside. A unit fails when it fails two of three. Check (e), added 2026-12-13: a unit that would pass but where both translators listed the same {T['adj']} word as unsure is marked in doubt and does not pass, however well the renderings agree (firstdrafts_v04_doubt_note.md).{LATIN.METH if latin_flags else ''}{DESK.METH if desk_notes else ''}</p>")
    if P:
        app.append(f"<p class=\"small meth\">Flags, under each passage: {FLAG_NOTE}. Sentence by sentence, each rendering is compared with the Greek for numbers, negations and words of more or less, "
                     "and for the names of drugs and parts of the body (a name in the English with none in the Greek, or a name in the Greek with none in the English). "
                     "These are word-matching tests: a flag often comes from a sentence pair that is aligned a little off, a paraphrase or a name the model kept in Greek, "
                     "and a passage with no flag is not checked by them either. The flags play no part in the unit verdicts.</p>")

    unit_starts = []  # (parts index, book) per unit, for the split by book (v0.2.1)
    for u in units:
        unit_starts.append((len(parts), (u.get('books') or ['1'])[0]))
        uid = u["unit_id"]
        ck = checks["units"].get(uid, {})
        verdict = ck.get("verdict", "insufficient")
        rows = by_unit.get(uid, [])
        a_eng = ((rend["A"].get(uid) or {}).get("response") or {}).get("translation", "")
        b_eng = ((rend["B"].get(uid) or {}).get("response") or {}).get("translation", "")
        spans_g, spans_a, spans_b = [], [], []
        for r in rows:
            agree = r.get("agree")
            cls = "agree" if agree == "y" else ("differ" if agree == "n" else "one")
            lemma = r["dilemma_lemma"] or r["odycy_lemma"]
            spans_g.append((r["surface"].strip(".,;:·"), cls, f"{lemma} · A: {r['rendering_A']} · B: {r['rendering_B']}"))
            if r["rendering_A"]:
                spans_a.append((r["rendering_A"], cls, f"{r['surface']} ({lemma}) · B: {r['rendering_B'] or '—'}"))
            if r["rendering_B"]:
                spans_b.append((r["rendering_B"], cls, f"{r['surface']} ({lemma}) · A: {r['rendering_A'] or '—'}"))
        a_ck, b_ck, c_ck = ck.get("a", {}), ck.get("b", {}), ck.get("c", {})
        uk = T["uncertain_key"]
        if P:   # each half keeps its own markers: Kühn pages in books 1-5, entries in books 6-11
            mk, T["label"] = part_of[uid]["mk"], part_of[uid]["label"]
        parts.append(f"""<div class="unit {'fail' if verdict == 'fail' else ''}" id="{esc(uid)}">
<div class=uh><span class=id><a href="#{esc(uid)}">{esc(uid)}</a></span><span>{esc(u['locus'])}, ch. {esc(', '.join(u['chapters']))}</span>
<span class="tier-{u['difficulty_tier']}">difficulty {esc(u['difficulty_tier'])} ({u['punch_density_per100']}/100; thin {u['n_punch_thin']}, absent {u['n_punch_absent']})</span>
<span>(a) {mark(a_ck.get('verdict', 'not_run'))} (b) {mark(b_ck.get('verdict', 'n/a'))}{' ' + str(b_ck.get('agree')) + '/' + str(b_ck.get('n')) if b_ck.get('n') else ''} (c) {mark(c_ck.get('verdict', 'not_run'))}{' ' + str(c_ck.get('in_range')) + '/' + str(c_ck.get('n')) if c_ck.get('n') and c_ck.get('in_range') is not None else ''}
<span class=verdict>unit: {mark(verdict)}</span></span></div>
<div class=cols>
<div class="col grc" lang={src_lang}><div class=ch>{esc(T['col'])}</div>{highlight(u['greek'], spans_g, mk, T['label'])}</div>
<div class="col eng a"><div class=ch>Rendering A (fable-5-1){' · unsure: ' + esc(', '.join(((rend['A'].get(uid) or {}).get('response') or {}).get(uk, []) or [])) if ((rend['A'].get(uid) or {}).get('response') or {}).get(uk) else ''}</div>{highlight(a_eng, spans_a, mk, T['label']) if a_eng else '<em class=small>no rendering</em>'}</div>
<div class="col eng b"><div class=ch>Rendering B (opus-5-5){' · unsure: ' + esc(', '.join(((rend['B'].get(uid) or {}).get('response') or {}).get(uk, []) or [])) if ((rend['B'].get(uid) or {}).get('response') or {}).get(uk) else ''}</div>{highlight(b_eng, spans_b, mk, T['label']) if b_eng else '<em class=small>no rendering</em>'}</div>
</div>""")
        # (e) shared doubts (doubts.py, 2026-12-13): the source words both translators said they were unsure of, shown on
        # every page that has them, whether or not they count in the verdict (Sean Coughlin's southernwood case, Simp. 6.1.1)
        sh = (ck.get("e") or {}).get("shared") or []
        if sh:
            parts.append(f'<div class="flags doubts">Both translators unsure of: <span lang={src_lang}>{esc(", ".join(sh))}</span>. '
                         f'Agreement checks cannot vouch for these words; read them against the {esc(T["adj"])}.</div>')
        if latin_flags.get(uid):
            parts.append(LATIN.flags_html(latin_flags[uid], src_lang))
        if desk_notes.get(uid):
            parts.append(DESK.notes_html(desk_notes[uid], src_lang))
        if P:
            parts.append(flags_html(flags.get(uid, []), src_lang))
        if rows:
            parts.append(f"<details><summary>Term table ({len(rows)} targets)</summary><table class=tt><tr><th>{T['adj']}</th><th>{T['lemma_th']}</th><th>{T['lex']['short']}</th><th>tier</th><th>A</th><th>B</th><th>agree</th><th>judge A / B</th></tr>")
            for r in rows:
                hw = clean_headword(r["lsj_headword"]) if galen else r["lsj_headword"]
                lk = hw if galen else link_headword(hw)
                lsj = f'<a class=lsj href="{T["lex"]["link"].format(hw=esc(lk))}">{esc(hw)}</a> <span class=lsj>{esc(r["lsj_entry_id"])}, {esc(r["lsj_sense_count"])} sense(s)</span>' if r["lsj_entry_id"] else f'<span class=lsj>{T["lex"]["missing"]}</span>'
                tier = " ".join(x for x in (r["punch_tier"] and f"{T['tier_prefix']}:{r['punch_tier']}", r["tier_v3"] and f"v3:{r['tier_v3']}", r["fourway"] and f"4w:{r['fourway']}") if x)
                parts.append(f"<tr><td>{esc(r['surface'])}</td><td>{esc(r['dilemma_lemma'])}<br><span class=lsj>{T['tagger']} {esc(r['odycy_lemma'])}</span></td><td>{lsj}</td><td class=small>{esc(tier)}</td>"
                             f"<td>{esc(r['rendering_A'])}{' <span class=unc>unsure</span>' if r['uncertain_A'] == 'y' else ''}</td><td>{esc(r['rendering_B'])}{' <span class=unc>unsure</span>' if r['uncertain_B'] == 'y' else ''}</td>"
                             f"<td>{esc(r['agree'])}</td><td class=small>{esc(r.get('judge_A', ''))} / {esc(r.get('judge_B', ''))}</td></tr>")
            parts.append("</table></details>")
        parts.append("</div>")
    app.append(f"<p class=lic>{esc(T['credit'])} The renderings and apparatus are machine output published as a draft under CC BY-SA 4.0 (a translation of a CC BY-SA text) by William Pepperman (Galen Density Project, Montblanc Tech LLC); cite as: Pepperman, W. ({built.year}). <i>{T['series']}</i>: {esc(T['author'])}, <i>{esc(w['title_lat'])}</i> ({esc(w['title_eng'])}), machine first draft v0.1, github.com/Montblanctech/Galen, {T['doi']}; and say that it is an unverified machine draft. Corrections: <a href=\"{ISSUE_URL}\">issue template</a>.</p>")
    dest = root / slug
    dest.mkdir(parents=True, exist_ok=True)
    # Long works are split into one page per book so a phone can open them (v0.2.1, 2026-11-09: the 697-unit
    # Composition of Drugs by Kind made a 7 MB page). The work's index then carries the header, the apparatus and the contents.
    books = []
    for i, (start, bk) in enumerate(unit_starts):
        end = unit_starts[i + 1][0] if i + 1 < len(unit_starts) else len(parts)
        if not books or books[-1][0] != bk:
            books.append([bk, start, end, 0])
        books[-1][2] = end
        books[-1][3] += 1
    for f in dest.glob("book-*.html"):
        f.unlink()
    split = len(units) > SPLIT_OVER and len(books) > 1
    units_of: dict[str, list[dict]] = {}
    for u in units:
        units_of.setdefault((u.get("books") or ["1"])[0], []).append(u)

    def kuhn_range(us: list[dict]) -> str:
        """Kühn pages of a run of passages ("Kühn XI 379–458"); empty where the markers are entries, not pages."""
        if not galen or not us or not all(str(u.get("locus", "")).startswith("K. ") for u in us):
            return ""
        vol_ = us[0]["locus"].split()[1]
        pg = [int(x) for u in us for x in re.findall(r"\d+", " ".join(map(str, u.get("pages") or [])))]
        return f"Kühn {vol_} {min(pg)}–{max(pg)}" if pg else ""

    def facts(us: list[dict]) -> str:
        kr = kuhn_range(us) if len(us) < len(units) else (C.kuhn_label(w) if galen and w.get("kuhn_pages") else esc(T["cite_tail"]))
        bits = [kr, f"{len(us)} passages"]
        return "".join(f"<span>{b}</span>" for b in bits if b)

    def book_name(bk: str) -> str:
        return f"Book {C.NUM_WORDS.get(int(bk), bk)}" if str(bk).isdigit() else f"Book {bk}"

    lib = (pre + "first-drafts/") if galen else (pre + "method/")
    lib_name = "Library" if galen else "The method on other texts"
    short = w.get("short_eng") or w["title_eng"]
    end_name = "library" if galen else "method on other texts"

    def whead(bk: str | None, us: list[dict]) -> str:
        crumbs = f'<a href="{lib}">{lib_name}</a> › ' + (f'<a href="./">{esc(short)}</a> › Book {esc(bk)}' if bk else esc(short))
        cap = (f"Volume {C.ROMAN[vol]}" if vol else ("Galen of Pergamon" if galen else esc(T["author"]))) + (
            f" · Book {bk} of {len(books)}" if bk else (f" · {len(books)} books" if len(books) > 1 else ""))
        if vol:
            bg = (f'<div class=bg><img src="{pre}assets/img/scene-{vol}.webp" srcset="{pre}assets/img/scene-{vol}-sm.webp 800w, '
                  f'{pre}assets/img/scene-{vol}.webp 1600w" sizes="62vw" alt=""></div>')
            side = (f'<a class=incover href="{pre}#books"><img src="{pre}assets/img/cover-{vol}-sm.webp" alt="Cover of Volume {C.ROMAN[vol]}" '
                    f'width=300 height=450><div>Also in print<br><span>Volume {C.ROMAN[vol]} →</span></div></a>')
            cls = "whead"
        else:
            bg = f'<div class=bg><img src="{pre}assets/img/leather.webp" alt=""></div>'
            side = f'<div class=emb aria-hidden=true><img src="{pre}assets/img/logo.svg" alt="" width=256 height=256></div>' if galen else ""
            cls = "whead lea"
        return (f'<header class="{cls}">{bg}<div class=wrap><div><nav class=crumbs aria-label=Breadcrumb>{crumbs}</nav><div class=cap>{cap}</div>'
                f'<h1>{esc(w["title_eng"])}</h1><div class=lat>{esc(w["title_lat"])}</div><div class=facts>{facts(us)}</div></div>{side}</div></header>')

    def tools(bk: str | None, reading: bool = True) -> str:
        if split:
            i = [b[0] for b in books].index(bk) if bk else -1
            if i > 0:
                prev_ = f'<a href="book-{books[i - 1][0]}.html" aria-label="Previous book">‹</a>'
            elif i == 0:
                prev_ = '<a href="./" aria-label="Contents">‹</a>'
            else:
                prev_ = '<a href="./" aria-disabled=true aria-label="Previous book">‹</a>'
            nb = books[i + 1][0] if i + 1 < len(books) else None
            next_ = f'<a href="book-{nb}.html" aria-label="Next book">›</a>' if nb else '<a href="./" aria-disabled=true aria-label="Next book">›</a>'
            opts = f'<option value="./"{" selected" if not bk else ""}>Contents</option>' + "".join(
                f'<option value="book-{b}.html"{" selected" if b == bk else ""}>Book {b}</option>' for b, *_ in books)
            nav_ = f'<div class=bk>{prev_}<select data-go aria-label="Book">{opts}</select>{next_}</div>'
        else:
            nav_ = f'<div class=bk><a href="{lib}" aria-label="{lib_name}">‹</a><span class=muted>{esc(lib_name)}</span></div>'
        btns = (f'<button class=tbtn type=button data-toggle=greek aria-pressed=false>{T["adj"]}<span class=opt> beside</span></button>'
                '<button class="tbtn sz opt" type=button data-size=-1 aria-label="Smaller text">A−</button>'
                '<button class="tbtn sz opt" type=button data-size=1 aria-label="Larger text">A+</button>') if reading else ""
        return f"<div class=tools><div class=wrap>{nav_}{btns}</div></div>"

    apparatus = ('<section class=sch id=scholarly><div class=wrap style="padding-top:2.5rem;padding-bottom:1rem"><div class=apparatus>'
                 '<span class=sch-tag>Scholarly view</span><h2>About this translation</h2>' + "\n".join(app) + "</div></div></section>")
    rule_note = " A faint rule in the margin marks a passage the machine checks flagged."
    notice = (f'<p class="notice rd">A machine translation from {esc(T["author"])}\'s {T["adj"]}, not yet checked by a scholar.{rule_note} '
              f'<a href="#scholarly" data-show-sch>How it was made</a></p>')

    def text(chunks: list[tuple[str, list[str]]], heads: bool) -> str:
        out = ["<article class=text lang=en>"]
        for j, (bk, ps) in enumerate(chunks):
            if heads:
                out.append(f'<h2 class=bookh><span class=cap>{book_name(bk)}</span><span class=orn><i></i></span></h2>')
            elif j == 0:
                out.append('<h2 class=bookh><span class=vh>The text</span><span class=orn><i></i></span></h2>')
            if ps and (j == 0 or heads):
                # the opening passage of a book gets a drop cap; not where the English opens on a bracket or a numeral
                first = ps[0]
                m = re.search(r'class="col eng a"[^>]*>(?:<div class="?ch"?>.*?</div>)?\s*(?:<span class="?pb"?[^>]*>[^<]*</span>)?\s*(?:<mark[^>]*>)?\s*(.)', first, re.S)
                extra = ("bookstart " if j else "") + ("" if m and m.group(1).isalpha() else "nocap ")
                if extra:
                    first = re.sub(r'<div class="unit', '<div class="' + extra + 'unit', first, count=1)
                ps = [first] + ps[1:]
            out += ps
        return "\n".join(out + ["</article>"])

    def page(title: str, desc_: str, body: list[str]) -> str:
        return "\n".join([C.head(title, desc_, pre), C.mast(pre, "lib" if galen else "", progress=True), "<main id=main>"]
                         + body + ["</main>", C.foot(pre), "</body></html>"])

    title0 = f"{w['title_eng']} · {T['author']} in English · Galen Reader"
    if split:
        for i, (bk, a_, b_, n) in enumerate(books):
            # each book page gets its own title and description (they all carried the work's, 2026-11-13 audit)
            if i:
                prev_ = f'<a href="book-{books[i - 1][0]}.html"><small>Previous</small><b>‹ Book {books[i - 1][0]}</b></a>'
            else:
                prev_ = '<a href="./"><small>Back to</small><b>‹ Contents</b></a>'
            if i + 1 < len(books):
                next_ = f'<a class=n href="book-{books[i + 1][0]}.html"><small>Next</small><b>Book {books[i + 1][0]} →</b></a>'
            else:
                next_ = f'<a class=n href="{lib}"><small>The end · back to</small><b>The {end_name} →</b></a>'
            body = [whead(bk, units_of[bk]), tools(bk), apparatus, notice, text([(bk, parts[a_:b_])], True),
                    f"<nav class=next aria-label=Books>{prev_}{next_}</nav>"]
            (dest / f"book-{bk}.html").write_text(page(f"Book {bk} · " + title0, f"Book {bk} of {desc}", body), encoding="utf-8")
        toc = "".join(
            f'<li><a href="book-{bk}.html"><span class=no>{bk}</span><span class=t>{book_name(bk)}</span><span class=r>'
            + " · ".join(x for x in (kuhn_range(units_of[bk]), f"{n} passages") if x)
            + "</span></a></li>" for bk, a_, b_, n in books)
        body = [whead(None, units), tools(None, reading=False), apparatus, notice.replace(rule_note, ""),
                f'<section class=wrap><h2 class="bookh contents"><span class=cap>Contents</span><span class=orn><i></i></span></h2><ol class=toc>{toc}</ol></section>']
        (dest / "index.html").write_text(page(title0, desc, body), encoding="utf-8")
    else:
        chunks = [(bk, parts[a_:b_]) for bk, a_, b_, n in books]
        nxt = f'<nav class=next aria-label="Back to the {end_name}"><a class=n href="{lib}"><small>The end · back to</small><b>The {end_name} →</b></a></nav>'
        body = [whead(None, units), tools(None), apparatus, notice, text(chunks, len(books) > 1), nxt]
        (dest / "index.html").write_text(page(title0, desc, body), encoding="utf-8")
    (dest / "data.json").write_text(json.dumps({"work": w, "units": units, "term_table": tt, "checks": checks, "renderings": {t: [{"unit_id": k, "model": v["model"], "backend": v["backend"], "translation": ((v.get("response") or {}).get("translation", ""))} for k, v in rend[t].items()] for t in RENDERINGS}}, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {dest / 'index.html'} ({(dest / 'index.html').stat().st_size:,} bytes), {len(units)} units, verdicts {dict(Counter(checks['units'].get(u['unit_id'], {}).get('verdict', 'none') for u in units))}")
    # the library page (docs/first-drafts/index.html) is landing.py's, rebuilt from every work's data after this

if __name__ == "__main__":
    main()
    if "--dest" not in sys.argv:   # a page written elsewhere (scratch) never rebuilds the public landing page
        import landing  # the front page and the drafts index are rebuilt from every work's data (2026-11-10)
        landing.main()
