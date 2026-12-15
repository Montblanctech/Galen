"""Tests for the generic First Drafts front end (pipeline/firstdrafts/generic.py): TEI tokenizer + unit splitter.

Synthetic TEI for the two unit modes (page breaks snapped to sentence ends, as for Kühn pages; section divs, as for a
Perseus Latin edition), the Latin sentence-end rule, and a data-dependent regression against a published Galen work.
"""
import json
import sys
from pathlib import Path

import pytest

GDM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GDM / "pipeline"))
sys.path.insert(0, str(GDM / "pipeline" / "firstdrafts"))

import generic  # noqa: E402

TEI = '<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><title>x</title></teiHeader><text><body><div type="edition">{}</div></body></text></TEI>'


def write_tei(tmp_path, body: str) -> Path:
    p = tmp_path / "t.xml"
    p.write_text(TEI.format(body), encoding="utf-8")
    return p


def units_of(toks, bounds):
    return [[t["surface"] for t in toks[a:b]] for a, b in zip(bounds, bounds[1:])]


def pb_cfg(min_tokens=1):
    cfg = generic.galen_config("adversus-lycum")
    cfg["unit"]["min_tokens"] = min_tokens
    return cfg


def test_page_break_snaps_back_to_sentence_end(tmp_path):
    xml = write_tei(tmp_path, '<div type="textpart" subtype="chapter" n="1"><p><pb n="10"/>α β. γ δ <pb n="11"/>ε ζ. η θ.</p></div>')
    cfg = pb_cfg()
    toks = generic.tei_tokens(xml, cfg)
    assert [t["surface"] for t in toks] == ["[10]", "α", "β.", "γ", "δ", "[11]", "ε", "ζ.", "η", "θ."]
    assert toks[3]["page"] == "10" and toks[6]["page"] == "11" and toks[1]["chapter"] == "1"
    bounds = generic.unit_boundaries(toks, cfg["unit"])
    # the break at [11] falls mid-sentence ('γ δ [11] ε ζ.'), so the unit boundary moves back to after 'β.'
    assert units_of(toks, bounds) == [["[10]", "α", "β."], ["γ", "δ", "[11]", "ε", "ζ.", "η", "θ."]]


def test_break_without_sentence_end_cuts_at_the_break_and_short_units_merge(tmp_path):
    xml = write_tei(tmp_path, '<p><pb n="1"/>a b c <pb n="2"/>d e. f <pb n="3"/>g h.</p>')
    cfg = pb_cfg()
    toks = generic.tei_tokens(xml, cfg)
    b1 = generic.unit_boundaries(toks, cfg["unit"])
    assert units_of(toks, b1) == [["[1]", "a", "b", "c"], ["[2]", "d", "e."], ["f", "[3]", "g", "h."]]
    cfg["unit"]["min_tokens"] = 4   # the 3-token middle unit merges forward into the next one
    b2 = generic.unit_boundaries(toks, cfg["unit"])
    assert units_of(toks, b2) == [["[1]", "a", "b", "c"], ["[2]", "d", "e.", "f", "[3]", "g", "h."]]


def test_trailing_page_break_with_no_words_joins_previous_unit(tmp_path):
    xml = write_tei(tmp_path, '<p><pb n="1"/>a b. c d.<pb n="2"/></p>')
    cfg = pb_cfg()
    toks = generic.tei_tokens(xml, cfg)
    assert units_of(toks, generic.unit_boundaries(toks, cfg["unit"])) == [["[1]", "a", "b.", "c", "d.", "[2]"]]


SECTION_UNIT = {
    "break": {"tag": "div", "match": {"subtype": "section"}, "attr": "n", "ref": "{book}.{chapter}.{n}"},
    "levels": [{"name": "book", "tag": "div", "match": {"subtype": "book"}, "attr": "n"},
               {"name": "chapter", "tag": "div", "match": {"subtype": "chapter"}, "attr": "n"}],
    "reset_ref_on_level": True, "sentence_end": [".", "?", "!"], "sentence_end_strip": ")]\"'",
    "not_sentence_end_re": r"^(?:[A-Z]|Cn|Sp)\.$", "min_tokens": 1,
    "id": {"prefix": "X.", "range": "-"}, "locus": {"prefix": "X ", "range": "–"},
}


def lat_cfg(**unit):
    return {"lang": "lat", "text": {"normalize": "nfc", "skip": ["note", "app", "rdg", "teiHeader", "del"]},
            "unit": {**generic.DEFAULT_UNIT, **SECTION_UNIT, **unit}}


def test_section_divs_give_hierarchical_refs_and_skip_notes_but_keep_tails(tmp_path):
    body = ('<div type="textpart" subtype="book" n="3"><head>LIBER III</head>'
            '<div type="textpart" subtype="chapter" n="pr"><div type="textpart" subtype="section" n="1">'
            '<p>Una duae <del>falsa</del> tres. <!-- c --> quattuor<note>n</note> quinque.</p></div>'
            '<div type="textpart" subtype="section" n="2"><p>Sex septem.</p></div></div>'
            '<div type="textpart" subtype="chapter" n="1"><div type="textpart" subtype="section" n="1"><p>Octo novem.</p></div></div></div>')
    xml = write_tei(tmp_path, body)
    cfg = lat_cfg()
    toks = generic.tei_tokens(xml, cfg)
    surf = [t["surface"] for t in toks]
    assert surf == ["LIBER", "III", "[3.pr.1]", "Una", "duae", "tres.", "quattuor", "quinque.", "[3.pr.2]", "Sex", "septem.", "[3.1.1]", "Octo", "novem."]
    head = toks[0]
    assert head["head"] and head["page"] is None and head["book"] == "3"   # ref reset on entering the book div
    assert toks[3]["chapter"] == "3.pr" and toks[12]["chapter"] == "3.1" and toks[12]["page"] == "3.1.1"
    bounds = generic.unit_boundaries(toks, cfg["unit"])
    # the title line joins the first section's unit instead of becoming a unit of its own
    assert units_of(toks, bounds) == [surf[0:8], surf[8:11], surf[11:]]


def test_latin_sentence_end_rule():
    is_end = generic.sentence_end_fn(lat_cfg()["unit"])
    assert is_end("dixit.") and is_end('dixit."') and is_end("dixit.)") and is_end("venit?")
    assert not is_end("C.") and not is_end("Cn.") and not is_end("dixit,") and not is_end("dixit;")
    galen_end = generic.sentence_end_fn(generic.galen_config("adversus-lycum")["unit"])
    assert galen_end("λέγει;") and galen_end("λέγει.") and not galen_end("λέγει·")   # Greek ; is the question mark


def test_ordered_refs():
    assert generic._ordered(["10", None, "9", "10"], "int") == ["9", "10"]
    assert generic._ordered(["3.pr.2", "3.pr.1", "3.pr.2"], "doc") == ["3.pr.2", "3.pr.1"]
    assert generic._ordered(["2.3a", "2.10", "2.3"], "key") == ["2.3", "2.3a", "2.10"]


def test_shipped_configs_load():
    cfg = generic.load_config(GDM / "pipeline" / "firstdrafts" / "configs" / "vitruvius-3.json")
    assert cfg["lang"] == "lat" and cfg["unit"]["break"]["tag"] == "div" and cfg["targets"]["rule"] == "lexicon_rarity"
    g = generic.galen_config("adversus-lycum")
    assert g["unit"]["id"]["prefix"] == "K18a." and g["targets"]["rule"] == "galen" and g["unit"]["min_tokens"] == 25
    shipped = generic.load_config(GDM / "pipeline" / "firstdrafts" / "configs" / "adversus-lycum.json")
    assert {k: shipped[k] for k in ("unit", "tagger", "lexicon", "tei", "text", "profile")} == {k: g[k] for k in ("unit", "tagger", "lexicon", "tei", "text", "profile")}


PUBLISHED = GDM / "outputs" / "firstdrafts" / "adversus-lycum"
NEEDS = [GDM / "data" / "raw_xml" / "urn_cts_greekLit_tlg0057.tlg093.1st1K-grc1.xml",
         GDM / "data" / "lemmatized" / "galen_nonmedical" / "urn_cts_greekLit_tlg0057.tlg093.1st1K-grc1.jsonl", PUBLISHED / "units.jsonl"]


@pytest.mark.skipif(not all(p.exists() for p in NEEDS), reason="needs the Galen TEI, odyCy stream and published units")
def test_galen_config_reproduces_published_adversus_lycum():
    res = generic.build(generic.galen_config("adversus-lycum"))
    old = [json.loads(l) for l in (PUBLISHED / "units.jsonl").open(encoding="utf-8")]
    new = [{k: v for k, v in u.items() if k != "books"} for u in res["units"]]   # 'books' was added to units.py after cycle 1
    assert new == old
    import csv
    assert res["targets"] == [{**r, "target_no": int(r["target_no"])} for r in csv.DictReader((PUBLISHED / "targets.csv").open(encoding="utf-8"))]


# Regression, 2026-12-13 (reported by Sean Coughlin for Simple Drugs 6-11): a book's preface, the text between the book
# div and its first section, had no marker of its own, so it was glued to the last entry of the book before, and the
# keep filter then dropped book 6's preface with book 5. `marker_ref` on the book level opens a unit there.
def test_marker_ref_gives_a_book_preface_its_own_unit(tmp_path):
    body = ('<div type="textpart" subtype="book" n="6"><div type="textpart" subtype="chapter" n="1">'
            '<div type="textpart" subtype="section" n="1"><p>Una duae.</p></div></div></div>'
            '<div type="textpart" subtype="book" n="7"><head>LIBER VII</head><p>Prooemium longum est.</p>'
            '<div type="textpart" subtype="chapter" n="1"><div type="textpart" subtype="section" n="1"><p>Tres quattuor.</p></div></div></div>')
    xml = write_tei(tmp_path, body)
    old = lat_cfg()
    toks = generic.tei_tokens(xml, old)
    surf = [t["surface"] for t in toks]
    # without marker_ref, book 7's title and preface sit in the unit of 6.1.1, the last entry of book 6
    assert units_of(toks, generic.unit_boundaries(toks, old["unit"]))[0] == surf[:surf.index("[7.1.1]")]
    new = lat_cfg()
    new["unit"]["levels"] = [dict(new["unit"]["levels"][0], marker_ref="{book}.pr"), new["unit"]["levels"][1]]
    toks = generic.tei_tokens(xml, new)
    units = units_of(toks, generic.unit_boundaries(toks, new["unit"]))
    assert units == [["[6.pr]", "[6.1.1]", "Una", "duae."], ["[7.pr]", "LIBER", "VII", "Prooemium", "longum", "est."],
                     ["[7.1.1]", "Tres", "quattuor."]]
    assert {t["book"] for t in toks if t["surface"] in ("Prooemium", "LIBER")} == {"7"}


def test_short_entry_before_a_preface_joins_the_entry_before_it(tmp_path):
    body = ('<div type="textpart" subtype="book" n="8"><div type="textpart" subtype="chapter" n="1">'
            '<div type="textpart" subtype="section" n="1"><p>a b c d e.</p></div>'
            '<div type="textpart" subtype="section" n="2"><p>f.</p></div></div></div>'
            '<div type="textpart" subtype="book" n="9"><p>g h i j k.</p>'
            '<div type="textpart" subtype="chapter" n="1"><div type="textpart" subtype="section" n="1"><p>l m n o p.</p></div></div></div>')
    xml = write_tei(tmp_path, body)
    cfg = lat_cfg(min_tokens=3)
    cfg["unit"]["levels"] = [dict(cfg["unit"]["levels"][0], marker_ref="{book}.pr"), cfg["unit"]["levels"][1]]
    toks = generic.tei_tokens(xml, cfg)
    units = units_of(toks, generic.unit_boundaries(toks, cfg["unit"]))
    # 8.1.2 ('f.') is too short: it joins 8.1.1, never the preface of book 9
    assert ["[8.1.2]", "f."] == units[0][-2:] and units[1][0] == "[9.pr]"


# Regression, 2026-12-13: in page-based works a <pb> just before a book div still carries the previous book, so a unit's
# books must come from its words, not from every token in it (the opening of book N+1 was filed under book N).
def test_page_marker_before_a_book_div_keeps_the_previous_book(tmp_path):
    body = ('<div type="textpart" subtype="book" n="1"><p><pb n="10"/>α β.</p></div><pb n="11"/>'
            '<div type="textpart" subtype="book" n="2"><head>ΒΙΒΛΙΟΝ Β.</head><p>γ δ.</p></div>')
    xml = write_tei(tmp_path, body)
    toks = generic.tei_tokens(xml, pb_cfg())
    by = {t["surface"]: t.get("book") for t in toks}
    assert by["[11]"] == "1" and by["ΒΙΒΛΙΟΝ"] == "2" and by["γ"] == "2"
    unit = [t for t in toks if t["surface"] in ("[11]", "ΒΙΒΛΙΟΝ", "Β.", "γ", "δ.")]
    assert generic._ordered([t.get("book") for t in unit if not t.get("pb")], "int") == ["2"]


def test_units_py_page_marker_before_a_book_div_keeps_the_previous_book(tmp_path):
    units = pytest.importorskip("units")  # the page-based splitter of the Galen works (needs beta_code)
    body = ('<div type="textpart" subtype="book" n="1"><p><pb n="10"/>α β.</p></div><pb n="11"/>'
            '<div type="textpart" subtype="book" n="2"><head>ΒΙΒΛΙΟΝ Β.</head><p>γ δ.</p></div>')
    toks = units.tei_tokens(write_tei(tmp_path, body))
    by = {t["surface"]: t.get("book") for t in toks}
    assert by.get("[11]") == "1" and by["γ"] == "2"


# Regression, 2026-12-15: the same page marker also carries the previous chapter, so a book's opening section was
# labelled with the last chapter of the book before ("K. XIII 946, ch. 6.17, 7.1"). Chapters come from the words too.
def test_page_marker_before_a_chapter_div_keeps_the_previous_chapter(tmp_path):
    body = ('<div type="textpart" subtype="book" n="1"><div type="textpart" subtype="chapter" n="5"><p><pb n="10"/>α β.</p>'
            '</div></div><pb n="11"/><div type="textpart" subtype="book" n="2"><div type="textpart" subtype="chapter" n="1">'
            '<head>ΒΙΒΛΙΟΝ Β.</head><p>γ δ.</p></div></div>')
    toks = generic.tei_tokens(write_tei(tmp_path, body), pb_cfg())
    unit = [t for t in toks if t["surface"] in ("[11]", "ΒΙΒΛΙΟΝ", "Β.", "γ", "δ.")]
    words = [t["chapter"] for t in unit if not t.get("pb")]
    assert len(set(words)) == 1 and words[0] != [t for t in unit if t.get("pb")][0]["chapter"]


def test_published_units_list_only_chapters_of_their_own_books():
    root = Path(__file__).resolve().parents[1] / "outputs" / "firstdrafts"
    for f in sorted(root.glob("*/units.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            u = json.loads(line)
            books = set(u.get("books") or [])
            for c in u.get("chapters") or []:
                if "." in c and books:
                    assert c.split(".")[0] in books, (f.parent.name, u["unit_id"], c, sorted(books))


# (e) shared doubts, 2026-12-13: Sean Coughlin's southernwood case (Simp. 6.1.1) passed (a), (b) and (c) although both
# translators listed τρίψις and εἰληφυῖα as words they were unsure of.
def test_shared_doubts_match_accent_blind_and_inside_phrases():
    import doubts
    a = ["τρίψις", "εἰληφυῖα", "εἴτε τὸ πρὸς τούτοις ἓν ἐκ πολλῶν δηλοῦσιν", "συγχωρήσειεν"]
    b = ["τριψις", "εἰληφυῖα αὐτοῦ", "εἴτε τὸ πρὸς τούτοις ἓν ἐκ πολλῶν δηλοῦσιν", "ὠμηλύσει"]
    assert doubts.shared_doubts(a, b) == ["τρίψις", "εἰληφυῖα", "εἴτε τὸ πρὸς τούτοις ἓν ἐκ πολλῶν δηλοῦσιν"]
    assert doubts.shared_doubts(["ἀβρότονον"], ["ἀψίνθιον"]) == [] and doubts.shared_doubts([], ["x"]) == []
