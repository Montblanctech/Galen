"""Desk notes, desk.py: the desk draft and its notes under a passage."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline" / "firstdrafts"))
import desk  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs" / "firstdrafts"
DOCS = Path(__file__).resolve().parents[2] / "docs" / "first-drafts"


def test_southernwood_note_names_the_latin():
    d = desk.load(OUT / "simpl-med-6-11")["Simp.6.1.1"]
    tri = [n for n in d["notes"] if "τρίψις" in n["greek"]]
    assert tri and "pulvis" in tri[0]["note"] and d["translation"]


def test_desk_units_exist_and_every_note_is_whole():
    n_units = 0
    for p in OUT.glob("*/desk_notes.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        ids = {json.loads(l)["unit_id"] for l in (p.parent / "units.jsonl").open(encoding="utf-8")}
        assert set(d["units"]) == set(d["sample_units"]) <= ids, p
        for u in d["units"].values():
            assert u["translation"].strip()
            for n in u["notes"]:
                assert n["greek"] and n["english"] and n["decided_by"] in desk.BY, p
        n_units += len(d["units"])
    assert n_units == 100


def test_line_escapes_and_is_empty_without_a_draft():
    assert desk.notes_html(None) == "" and desk.notes_html({}) == ""
    h = desk.notes_html({"translation": "a <b> c", "uncertain_greek": ["τρίψις"],
                         "notes": [{"greek": "<τρίψις>", "english": "rubbing", "decided_by": "latin", "note": "n & m"}]})
    assert "&lt;τρίψις&gt;" in h and "a &lt;b&gt; c" in h and "Kühn's Latin" in h and "n &amp; m" in h and "1 decision noted" in h


def test_page_shows_the_southernwood_desk_note():
    s = (DOCS / "simpl-med" / "book-6.html").read_text(encoding="utf-8")
    assert "Desk notes (" in s and "The desk draft and its notes" in s


def test_ingest_groups_by_work(tmp_path):
    (tmp_path / "w").mkdir(); (tmp_path / "in").mkdir(); (tmp_path / "d").mkdir()
    (tmp_path / "in" / "batch00.json").write_text(json.dumps([{"unit_id": "u1", "work": "w"}]), encoding="utf-8")
    (tmp_path / "d" / "batch00.json").write_text(json.dumps([{"unit_id": "u1", "translation": "t", "uncertain_greek": [],
        "decisions": [{"greek": "g", "english": "e", "decided_by": "lsj", "note": "n", "extra": 1}]}]), encoding="utf-8")
    assert desk.ingest(tmp_path / "d", tmp_path / "in", out=tmp_path) == {"w": 1}
    d = json.loads((tmp_path / "w" / "desk_notes.json").read_text(encoding="utf-8"))
    assert d["units"]["u1"]["notes"] == [{"greek": "g", "english": "e", "decided_by": "lsj", "note": "n"}]
