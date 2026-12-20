"""Check (f), latin.py: the Kühn's-Latin line under a passage."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "pipeline" / "firstdrafts"))
import latin  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs" / "firstdrafts"
DOCS = Path(__file__).resolve().parents[2] / "docs" / "first-drafts"


def test_southernwood_is_flagged_with_the_latin():
    fl = latin.load(OUT / "simpl-med-6-11")["Simp.6.1.1"]
    tri = [f for f in fl if latin.key_of(f["greek"]) == "τριψισ"]
    assert tri and "pulvis" in tri[0]["clash_latin"] and set(tri[0]["drafts"]) == {"A", "B"}


def test_flagged_units_exist_and_were_sampled():
    for p in OUT.glob("*/latin_check.json"):
        d = json.loads(p.read_text(encoding="utf-8"))
        ids = {json.loads(l)["unit_id"] for l in (p.parent / "units.jsonl").open(encoding="utf-8")}
        assert set(d["units"]) <= set(d["sample_units"]) <= ids, p


def test_line_escapes_and_is_empty_without_flags():
    assert latin.flags_html([]) == ""
    h = latin.flags_html([{"greek": "<τρίψις>", "drafts": ["A"], "type": "mis-sense", "clash_latin": "pulvis", "clash_greek": "", "fits": "powder", "reason": "r"}])
    assert "&lt;τρίψις&gt;" in h and "<i lang=la>pulvis</i>" in h and "places to look" in h


def test_page_shows_the_southernwood_line():
    s = (DOCS / "simpl-med" / "book-6.html").read_text(encoding="utf-8")
    assert "Kühn's Latin check" in s and "pulvis hujas fumptus" in s


def test_ingest_drops_what_the_key_calls_false(tmp_path):
    (tmp_path / "w").mkdir()
    fl = {"kept": [{"unit": "u1", "greek": "τρίψις", "drafts": ["A"]}, {"unit": "u1", "greek": "τίνες", "drafts": ["B"]}]}
    (tmp_path / "f.json").write_text(json.dumps(fl), encoding="utf-8")
    (tmp_path / "u.json").write_text(json.dumps([{"unit_id": "u1", "work": "w"}]), encoding="utf-8")
    (tmp_path / "k.json").write_text(json.dumps({"items": [{"unit": "u1", "stem": "τινεσ", "label": "false"}]}), encoding="utf-8")
    c = latin.ingest(tmp_path / "f.json", tmp_path / "u.json", tmp_path / "k.json", out=tmp_path)
    d = json.loads((tmp_path / "w" / "latin_check.json").read_text(encoding="utf-8"))
    assert c["w"] == 1 and [f["greek"] for f in d["units"]["u1"]] == ["τρίψις"]
