"""The book-opening guard (pipeline/firstdrafts/book_openings.py), added 2026-12-15.

Sean Coughlin found that in Simple Drugs 6-11 each book's title and preface sat under the last entry of the book
before, and book 6's preface was missing. These tests rebuild that bug from synthetic TEI and check that the guard
stops it, that the fixed config passes, and that every published work passes (this last test runs in CI on every
push and pull request, so a bad units.jsonl cannot reach the site unnoticed).
"""
import json
import sys
from pathlib import Path

import pytest

GDM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GDM / "pipeline"))
sys.path.insert(0, str(GDM / "pipeline" / "firstdrafts"))

import book_openings  # noqa: E402

generic = pytest.importorskip("generic")  # needs lxml

TEI = '<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><title>x</title></teiHeader><text><body><div type="edition">{}</div></body></text></TEI>'

# Two books; book 7 has a title and a preface before its first section, as in Simple Drugs 6-11.
BODY = ('<div type="textpart" subtype="book" n="6"><div type="textpart" subtype="chapter" n="1">'
        '<div type="textpart" subtype="section" n="1"><p>Una duae tres quattuor.</p></div></div></div>'
        '<div type="textpart" subtype="book" n="7"><head>LIBER VII</head><p>Prooemium longum est.</p>'
        '<div type="textpart" subtype="chapter" n="1"><div type="textpart" subtype="section" n="1"><p>Tres quattuor.</p></div></div></div>')


def cfg(marker_ref: bool) -> dict:
    book = {"name": "book", "tag": "div", "match": {"subtype": "book"}, "attr": "n"}
    if marker_ref:
        book["marker_ref"] = "{book}.pr"
    unit = {**generic.DEFAULT_UNIT,
            "break": {"tag": "div", "match": {"subtype": "section"}, "attr": "n", "ref": "{book}.{chapter}.{n}"},
            "levels": [book, {"name": "chapter", "tag": "div", "match": {"subtype": "chapter"}, "attr": "n"}],
            "reset_ref_on_level": True, "sentence_end": ["."], "sentence_end_strip": "", "not_sentence_end_re": None,
            "min_tokens": 1}
    return {"lang": "lat", "text": {"normalize": "nfc", "skip": ["note", "teiHeader"]}, "unit": unit}


def split(tmp_path, c):
    p = tmp_path / "t.xml"
    p.write_text(TEI.format(BODY), encoding="utf-8")
    toks = generic.tei_tokens(p, c)
    return toks, generic.unit_boundaries(toks, c["unit"])


def test_guard_catches_a_preface_glued_to_the_book_before(tmp_path):
    toks, bounds = split(tmp_path, cfg(marker_ref=False))
    problems = book_openings.check_tokens(toks, bounds)
    assert len(problems) == 1 and problems[0].startswith("T1") and "Prooemium" in problems[0] and "marker_ref" in problems[0]


def test_guard_catches_a_kept_book_opening_that_the_keep_filter_would_drop(tmp_path):
    toks, bounds = split(tmp_path, cfg(marker_ref=False))
    problems = book_openings.check_tokens(toks, bounds, keep_vals={"7"})
    assert any(p.startswith("T2") and "Prooemium" in p for p in problems)


def test_guard_passes_the_fixed_config(tmp_path):
    toks, bounds = split(tmp_path, cfg(marker_ref=True))
    assert book_openings.check_tokens(toks, bounds) == []
    assert book_openings.check_tokens(toks, bounds, keep_vals={"7"}) == []
    assert book_openings.check_tokens(toks, bounds, keep_vals={"7", "8"}) == ["T3 kept book 8 has no units"]


def test_require_stops_the_stage():
    with pytest.raises(SystemExit, match="book-opening check failed"):
        book_openings.require(["T1 x"], "work")
    book_openings.require([], "work")


UCFG = {"break": {"ref": "{book}.{chapter}.{n}"}, "levels": [{"name": "book", "marker_ref": "{book}.pr"}],
        "keep": {"level": "book", "values": ["6", "7"]}}


def u(uid, pages, books):
    return {"unit_id": uid, "pages": pages, "books": books}


def test_published_units_rules():
    good = [u("Simp.6.pr", ["6.pr", "6.1.1"], ["6"]), u("Simp.7.pr", ["7.pr"], ["7"]), u("Simp.7.1.1", ["7.1.1"], ["7"])]
    assert book_openings.check_units(good, UCFG) == []
    # the units as they were before the 2026-12-13 fix: book 7's opening inside book 6's last entry, no prefaces
    old = [u("Simp.6.1.1", ["6.1.1"], ["6", "7"]), u("Simp.7.1.1", ["7.1.1"], ["7"])]
    codes = sorted(p.split()[0] for p in book_openings.check_units(old, UCFG))
    assert codes == ["U1", "U4", "U4"]
    back = good + [u("Simp.6.2.1", ["6.2.1"], ["6"])]
    assert [p.split()[0] for p in book_openings.check_units(back, UCFG)] == ["U2"]
    wrong_ref = [u("Simp.6.pr", ["6.pr"], ["6"]), u("Simp.7.pr", ["6.9.9"], ["7"])]
    assert any(p.startswith("U3") for p in book_openings.check_units(wrong_ref, UCFG))
    assert book_openings.check_units(good[:1], UCFG) == ["U5 kept book 7 has no units"]
    # page-based Galen works (no unit config): only the one-book and one-run rules apply
    assert book_openings.check_units([u("K13.1", ["1"], ["1"]), u("K13.2", ["2"], ["1", "2"])]) == [
        "U1 K13.2 lists books ['1', '2']: a book's opening is filed under the book before"]


def test_every_published_work_passes_the_book_opening_check():
    root = GDM / "outputs" / "firstdrafts"
    if not any(root.glob("*/units.jsonl")):
        pytest.skip("no published units")
    assert book_openings.check_published(root) == []


def test_translate_build_refuses_units_that_fail_the_check(tmp_path, monkeypatch):
    translate = pytest.importorskip("translate")
    out = tmp_path / "bad"
    out.mkdir()
    (out / "units.jsonl").write_text("\n".join(json.dumps(x) for x in [u("Simp.6.1.1", ["6.1.1"], ["6", "7"])]) + "\n", encoding="utf-8")
    monkeypatch.setattr(translate, "out_dir", lambda slug: out)
    monkeypatch.setattr(translate, "work_config", lambda slug: {"slug": slug, "galen": False, "unit": UCFG})
    monkeypatch.setattr(translate, "system_for", lambda work: "")
    with pytest.raises(SystemExit, match="book-opening check failed"):
        translate.cmd_build("bad")
    assert not (out / "requests.jsonl").exists()
