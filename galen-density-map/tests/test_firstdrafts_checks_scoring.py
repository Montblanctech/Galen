"""Tests for the scoring half of pipeline/firstdrafts/checks.py: the anchor gloss rule, the Greek comparison key,
Wilson intervals, memory consistency, check (d), and `score` end to end on a synthetic work (checks b and c and the
two-of-three unit rule; check (a) is patched in, since it needs Dilemma or LatinCy). No model is called.
"""
import csv
import json
import sys
from pathlib import Path

import pytest

GDM = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GDM / "pipeline"))
sys.path.insert(0, str(GDM / "pipeline" / "firstdrafts"))

import checks  # noqa: E402


# ---------------------------------------------------------------- small functions

@pytest.mark.parametrize("gloss, ok", [
    ("nail", True), ("the hoof", True), ("more readily", True), ("to strike with a hammer", True),
    ("talons, claws", False),            # punctuation: a fragment of the entry, not a gloss
    ("also ος", False), ("in", False), ("older vέπος SIG 9", False),    # cycle 1's defective anchors
    ("gen of", False), ("of the", False), ("", False), ("Nail", True),
    ("a b c d e f gloss", False),        # more than six words
])
def test_valid_anchor_gloss(gloss, ok):
    assert checks.valid_anchor_gloss(gloss) is ok


def test_gkey_folds_case_accents_punctuation_and_final_sigma():
    assert checks.gkey("Ὄνυξι,") == "ονυξι"
    assert checks.gkey("λόγος.") == "λογοσ"
    assert checks.gkey("ΛΟΓΟΣ") == checks.gkey("λογος")


def test_wilson():
    assert checks.wilson(0, 0) is None
    assert checks.wilson(5, 10) == [23.66, 76.34]
    lo, hi = checks.wilson(10, 10)
    assert hi == 100.0 and 69 < lo < 73


def test_bt_greek_reads_the_key_or_the_response():
    assert checks.bt_greek({"greek": "α β"}) == "α β"
    assert checks.bt_greek({"response": {"greek": "γ"}}) == "γ"
    assert checks.bt_greek({"response": {"latin": "arma"}}, "latin") == "arma"
    assert checks.bt_greek({"response": "not parsed"}) == ""


def test_memory_consistency_counts_only_rows_with_a_prior():
    tt = [{"memory_consistent_A": "y", "memory_consistent_B": ""}, {"memory_consistent_A": "n", "memory_consistent_B": "y"},
          {"memory_consistent_A": "", "memory_consistent_B": ""}]
    assert checks.memory_consistency(tt) == {"A": {"n_with_prior": 2, "consistent": 1, "pct": 50.0},
                                             "B": {"n_with_prior": 1, "consistent": 1, "pct": 100.0}}


# ---------------------------------------------------------------- check (d)

def write_reference(out: Path, passages: list[dict], cal: list[str]):
    ref = out / "reference"
    ref.mkdir(parents=True, exist_ok=True)
    (ref / "calibration_map.json").write_text(json.dumps({"calibration_unit_ids": cal}), encoding="utf-8")
    (ref / "passages.jsonl").write_text("".join(json.dumps(p, ensure_ascii=False) + "\n" for p in passages), encoding="utf-8")


def d_row(uid, no, surface, a, b):
    return {"unit_id": uid, "target_no": str(no), "surface": surface, "rendering_A": a, "rendering_B": b}


def test_score_d_none_without_a_reference(tmp_path):
    assert checks.score_d(tmp_path, []) is None


def test_score_d_counts_only_targets_inside_the_passage(tmp_path):
    write_reference(tmp_path, [{"passage": 1, "unit_ids": ["U1"], "greek": "τοῖς ὄνυξι κνάσθω",
                                "english": "scratched with the nails"}], ["U1"])
    tt = [d_row("U1", 1, "ὄνυξι,", "nail", "claws"),       # inside; A agrees (plural folded), B does not
          d_row("U1", 2, "βδέλλας", "leeches", "leeches"),  # in the unit, outside the passage's lines: not counted
          d_row("U2", 3, "ὄνυξι", "nail", "nail"),          # another unit: not counted
          d_row("U1", 4, "κνάσθω", "", "scratched")]        # A gave nothing: counted for B only
    res = checks.score_d(tmp_path, tt)
    assert res["per_rendering"]["A"]["n"] == 1 and res["per_rendering"]["A"]["agree"] == 1
    assert res["per_rendering"]["B"]["n"] == 2 and res["per_rendering"]["B"]["agree"] == 1
    assert res["per_rendering"]["B"]["pct"] == 50.0
    assert res["per_rendering"]["B"]["meets_expected_min"] is False and res["per_rendering"]["B"]["below_halt_line"] is False
    assert tt[0]["ref_agree_A"] == "y" and tt[0]["ref_agree_B"] == "n" and tt[0]["ref_passage"] == "1"
    assert "ref_agree_A" not in tt[1]
    assert res["per_passage"] == {"1": {"A": {"n": 1, "agree": 1}, "B": {"n": 2, "agree": 1}}}
    assert len(res["items"]) == 3


# ---------------------------------------------------------------- score, end to end

TT_FIELDS = ["unit_id", "target_no", "surface", "punch_tier", "agree", "rendering_A", "rendering_B", "uncertain_A", "uncertain_B",
             "memory_consistent_A", "memory_consistent_B"]


def tt_row(uid, no, agree, punch="", ua="n"):
    return {"unit_id": uid, "target_no": str(no), "surface": f"w{no}", "punch_tier": punch, "agree": agree, "rendering_A": f"a{no}",
            "rendering_B": f"b{no}", "uncertain_A": ua, "uncertain_B": "n", "memory_consistent_A": "", "memory_consistent_B": ""}


UNITS = ["U1", "U2", "U3", "U4"]
TERMS = ([tt_row("U1", 1, "y", "thin"), tt_row("U1", 2, "y"), tt_row("U1", 3, "n", "absent", ua="y")]   # b 2/3 < 0.70: fail
         + [tt_row("U2", 4, "y"), tt_row("U2", 5, "y"), tt_row("U2", 6, "y", "thin")]                  # b 3/3: pass
         + [tt_row("U4", 7, "y")])                                                                      # b 1/1: pass; U3 none: n/a
A_RESULT = {"U1": ("fail", "pass"), "U2": ("pass", "pass"), "U3": ("pass", "missing"), "U4": ("fail", "fail")}
REAL_JUDGE = {("U1", 1, "A"): "in_range", ("U1", 1, "B"): "out_of_range", ("U1", 2, "A"): "out_of_range", ("U1", 2, "B"): "out_of_range",
              **{("U2", n, r): "in_range" for n in (4, 5) for r in "AB"}}


@pytest.fixture
def work(tmp_path, monkeypatch):
    monkeypatch.setenv("FIRSTDRAFTS_OUT", str(tmp_path / "out"))
    slug = "synthetic-work"
    out = tmp_path / "out" / slug
    out.mkdir(parents=True)
    with (out / "units.jsonl").open("w", encoding="utf-8") as fh:
        for i, uid in enumerate(UNITS):
            fh.write(json.dumps({"unit_id": uid, "work": slug, "locus": f"L{i}", "difficulty_tier": "low",
                                 "punch_density_per100": float(i)}) + "\n")
    with (out / "term_table.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=TT_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(TERMS)
    for t in "AB":
        (out / f"backtranslation_{t}.jsonl").write_text("", encoding="utf-8")

    def fake_a(out_, units, targets_by_unit, work_):
        return {(uid, t): {"term_recall": None, "content_recall": None, "verdict": v} for uid, vs in A_RESULT.items() for t, v in zip("AB", vs)}

    monkeypatch.setattr(checks, "score_a", fake_a)
    monkeypatch.setattr(checks, "work_config", lambda s: {"slug": s, "galen": True})
    return slug, out


def write_judge(tmp_path: Path, out: Path, wrong_controls: int = 0) -> Path:
    key = [{"item_id": f"r{i}", "kind": "real", "expected": "", "unit_id": u, "target_no": str(n), "rendering": r}
           for i, (u, n, r) in enumerate(REAL_JUDGE)]
    key += [{"item_id": f"an{i}", "kind": "anchor", "expected": "in_range", "unit_id": "", "target_no": "", "rendering": ""} for i in range(10)]
    key += [{"item_id": f"pl{i}", "kind": "plant", "expected": "out_of_range", "unit_id": "", "target_no": "", "rendering": ""} for i in range(10)]
    kp = tmp_path / "judge_key.csv"      # the key lives outside the work folder
    with kp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(key[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(key)
    ans = [{"item_id": f"r{i}", "verdict": v} for i, v in enumerate(REAL_JUDGE.values())]
    ans += [{"item_id": f"an{i}", "verdict": "out_of_range" if i < wrong_controls else "in_range"} for i in range(10)]
    ans += [{"item_id": f"pl{i}", "verdict": "out_of_range"} for i in range(10)]
    (out / "judge_answers.jsonl").write_text("".join(json.dumps(a) + "\n" for a in ans), encoding="utf-8")
    sheet = [{"item_id": f"an{i}", "english": "also ος" if i == 0 else "nail"} for i in range(10)]
    (out / "judge_sheet.jsonl").write_text("".join(json.dumps(s, ensure_ascii=False) + "\n" for s in sheet), encoding="utf-8")
    return kp


def test_score_two_of_three_rule_and_summary(tmp_path, work, capsys):
    slug, out = work
    kp = write_judge(tmp_path, out)
    checks.cmd_score(slug, kp, None)
    res = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    u = res["units"]
    assert [u[x]["a"]["verdict"] for x in UNITS] == ["fail", "pass", "missing", "fail"]
    assert [u[x]["b"]["verdict"] for x in UNITS] == ["fail", "pass", "n/a", "pass"]
    assert [u[x]["c"]["verdict"] for x in UNITS] == ["fail", "pass", "n/a", "n/a"]
    assert [u[x]["verdict"] for x in UNITS] == ["fail", "pass", "insufficient", "mixed"]
    assert u["U1"]["b"] == {"n": 3, "agree": 2, "rate": 0.667, "verdict": "fail"}
    assert u["U1"]["c"] == {"n": 4, "in_range": 1, "out_of_range": 3, "unsure": 0, "missing": 0, "share_in_range": 0.25, "verdict": "fail"}
    s = res["summary"]
    assert s["unit_verdicts"] == {"fail": 1, "pass": 1, "insufficient": 1, "mixed": 1}
    assert {k: s["a"][k] for k in ("pass", "fail", "n_a_or_not_run")} == {"pass": 1, "fail": 2, "n_a_or_not_run": 1}
    assert {k: s["b"][k] for k in ("pass", "fail", "n_a_or_not_run")} == {"pass": 2, "fail": 1, "n_a_or_not_run": 1}
    assert {k: s["c"][k] for k in ("pass", "fail", "n_a_or_not_run")} == {"pass": 1, "fail": 1, "n_a_or_not_run": 2}
    assert s["b_term_level"]["n"] == 7 and s["b_term_level"]["agree"] == 6 and s["b_term_level"]["pct"] == 85.71
    assert s["b_by_class"]["punch"] == {"n": 3, "agree": 2, "pct": 66.67, "wilson95": checks.wilson(2, 3)}
    assert s["b_by_class"]["fourway_only"]["n"] == 4
    assert s["c_gate"]["passed"] is True and s["c_gate"]["correct"] == 20
    assert s["uncertain_flags"] == {"A": 1, "B": 0}
    assert s["d_reference_agreement"] is None
    assert "density_vs_disagreement_spearman" not in s          # fewer than five units with a rate
    assert res["thresholds"] == checks.THRESHOLDS
    # the judge verdicts are written back into the term table, and the key is published beside the results
    rows = list(csv.DictReader((out / "term_table.csv").open(encoding="utf-8")))
    assert [r["judge_A"] for r in rows[:2]] == ["in_range", "out_of_range"]
    assert (out / "judge_key_PUBLISHED_AFTER_SCORING.csv").read_text(encoding="utf-8") == kp.read_text(encoding="utf-8")


def test_score_failed_gate_makes_c_exploratory(tmp_path, work):
    slug, out = work
    checks.cmd_score(slug, write_judge(tmp_path, out, wrong_controls=1), None)
    res = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    gate = res["summary"]["c_gate"]
    assert gate["passed"] is False and gate["correct"] == 19
    assert gate["defective_anchor_misses"] == 1                      # the missed anchor 'also ος' fails the gloss rule
    assert gate["note"] == "gate failed; all misses are anchors the validator should have rejected"
    assert {res["units"][x]["c"]["verdict"] for x in UNITS} == {"judge_failed_gate"}
    assert res["units"]["U1"]["c"]["exploratory_not_preregistered"]["verdict"] == "fail"
    assert res["summary"]["c_exploratory_not_preregistered"] == {"fail": 1, "pass": 1}
    assert [res["units"][x]["verdict"] for x in UNITS] == ["fail", "pass", "insufficient", "mixed"]


def test_score_without_judge_or_backtranslations(tmp_path, work):
    slug, out = work
    for t in "AB":
        (out / f"backtranslation_{t}.jsonl").unlink()
    checks.cmd_score(slug, None, None)
    res = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    assert {res["units"][x]["a"]["verdict"] for x in UNITS} == {"not_run"}
    assert {res["units"][x]["c"]["verdict"] for x in UNITS} == {"not_run"}
    # only (b) ran: one fail is "mixed", one pass or none is "insufficient" (a unit needs two checks to pass or fail)
    assert [res["units"][x]["verdict"] for x in UNITS] == ["mixed", "insufficient", "insufficient", "insufficient"]
    assert res["summary"]["c_gate"] is None and res["summary"]["a_mean_term_recall"] is None


def test_score_calibration_subset_halts_below_the_line(tmp_path, work):
    slug, out = work
    # U1 is the calibration unit; its reference shares no word with either rendering
    write_reference(out, [{"passage": 1, "unit_ids": ["U1"], "greek": "w1 w2 w3", "english": "something else entirely"}], ["U1"])
    with pytest.raises(SystemExit) as e:
        checks.cmd_score(slug, None, "calibration")
    assert e.value.code == 3
    res = json.loads((out / "checks_calibration.json").read_text(encoding="utf-8"))
    assert list(res["units"]) == ["U1"]
    assert res["summary"]["d_reference_agreement"]["per_rendering"]["A"] == {"n": 3, "agree": 0, "pct": 0.0, "wilson95": checks.wilson(0, 3),
                                                                            "meets_expected_min": False, "below_halt_line": True}
    assert res["units"]["U1"]["d"] == {"A": {"n": 3, "agree": 0}, "B": {"n": 3, "agree": 0}}
    assert not (out / "checks.json").exists()
    assert len((out / "reference" / "reference_agreement_items.jsonl").read_text(encoding="utf-8").splitlines()) == 6


def test_score_subset_calibration_needs_a_map(work):
    slug, out = work
    with pytest.raises(SystemExit):
        checks.cmd_score(slug, None, "calibration")


# ---------------------------------------------------------------- small judge sheets (2026-12-14)

def write_small_judge(tmp_path: Path, out: Path, tag: str, verdicts: dict, wrong_controls: int = 0) -> Path:
    """A small sheet: real items for the given (unit, target, rendering) keys, 20 controls, files judge_*_<tag>.*"""
    key = [{"item_id": f"s{i}", "kind": "real", "expected": "", "unit_id": u, "target_no": str(n), "rendering": r}
           for i, (u, n, r) in enumerate(verdicts)]
    key += [{"item_id": f"san{i}", "kind": "anchor", "expected": "in_range", "unit_id": "", "target_no": "", "rendering": ""} for i in range(10)]
    key += [{"item_id": f"spl{i}", "kind": "plant", "expected": "out_of_range", "unit_id": "", "target_no": "", "rendering": ""} for i in range(10)]
    kp = tmp_path / f"judge_key_{tag}.csv"
    with kp.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(key[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(key)
    ans = [{"item_id": f"s{i}", "verdict": v} for i, v in enumerate(verdicts.values())]
    ans += [{"item_id": f"san{i}", "verdict": "out_of_range" if i < wrong_controls else "in_range"} for i in range(10)]
    ans += [{"item_id": f"spl{i}", "verdict": "out_of_range"} for i in range(10)]
    (out / f"judge_answers_{tag}.jsonl").write_text("".join(json.dumps(a) + "\n" for a in ans), encoding="utf-8")
    (out / f"judge_sheet_{tag}.jsonl").write_text("".join(json.dumps({"item_id": f"san{i}", "english": "nail"}) + "\n" for i in range(10)), encoding="utf-8")
    return kp


def test_jpath_names_small_sheet_files_beside_the_work_s_own(tmp_path):
    assert checks.jpath(tmp_path, "judge_sheet.jsonl", None) == tmp_path / "judge_sheet.jsonl"
    assert checks.jpath(tmp_path, "judge_sheet.jsonl", "missing12") == tmp_path / "judge_sheet_missing12.jsonl"
    assert checks.jpath(tmp_path, "judge_sheet_meta.json", "missing12") == tmp_path / "judge_sheet_meta_missing12.json"


def test_read_unit_list_takes_commas_or_a_file(tmp_path):
    assert checks.read_unit_list(None) is None
    assert checks.read_unit_list("U1, U2,U3") == {"U1", "U2", "U3"}
    f = tmp_path / "units.txt"
    f.write_text("U4\nU2\n", encoding="utf-8")
    assert checks.read_unit_list(str(f)) == {"U2", "U4"}


def test_score_small_sheet_gives_c_to_its_units_only(tmp_path, work, capsys):
    slug, out = work
    kp = write_judge(tmp_path, out)                                               # the work's sheet: U4 has no item
    sk = write_small_judge(tmp_path, out, "new", {("U4", 7, "A"): "in_range", ("U4", 7, "B"): "in_range"})
    checks.cmd_score(slug, kp, None, [("new", sk)])
    res = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    u = res["units"]
    assert [u[x]["c"]["verdict"] for x in UNITS] == ["fail", "pass", "n/a", "pass"]
    assert u["U4"]["c"]["sheet"] == "new" and "sheet" not in u["U1"]["c"]
    assert u["U4"]["verdict"] == "pass"                                           # a fail, b pass, c pass
    s = res["summary"]
    assert s["c_gate"]["passed"] is True and s["c_gates_small_sheets"]["new"]["passed"] is True
    rows = list(csv.DictReader((out / "term_table.csv").open(encoding="utf-8")))
    assert [r["judge_A"] for r in rows if r["unit_id"] == "U4"] == ["in_range"]
    assert (out / "judge_key_new_PUBLISHED_AFTER_SCORING.csv").read_text(encoding="utf-8") == sk.read_text(encoding="utf-8")
    assert (out / "judge_key_PUBLISHED_AFTER_SCORING.csv").exists()


def test_score_small_sheet_with_a_failed_gate_touches_only_its_units(tmp_path, work):
    slug, out = work
    kp = write_judge(tmp_path, out)
    sk = write_small_judge(tmp_path, out, "new", {("U4", 7, "A"): "in_range", ("U4", 7, "B"): "in_range"}, wrong_controls=1)
    checks.cmd_score(slug, kp, None, [("new", sk)])
    res = json.loads((out / "checks.json").read_text(encoding="utf-8"))
    assert res["units"]["U4"]["c"]["verdict"] == "judge_failed_gate"
    assert res["units"]["U2"]["c"]["verdict"] == "pass"
    assert res["summary"]["c_gate"]["passed"] is True and res["summary"]["c_gates_small_sheets"]["new"]["passed"] is False


def test_score_small_sheet_needs_its_answers(tmp_path, work):
    slug, out = work
    with pytest.raises(SystemExit):
        checks.cmd_score(slug, None, None, [("new", tmp_path / "nokey.csv")])


BJ_FIELDS = ["unit_id", "target_no", "surface", "dilemma_lemma", "odycy_lemma", "lsj_entry_id", "lsj_headword", "lsj_entry_text",
             "greek_sentence", "rendering_A", "rendering_B"]
BJ_WORDS = ["nail", "hoof", "claw", "horn", "root", "leaf", "seed", "bark", "stem", "flower", "fruit", "thorn",
            "honey", "salt", "wine", "milk", "oil", "vinegar", "ash", "resin", "gum", "wax", "pitch", "lime"]


@pytest.fixture
def judge_work(tmp_path, monkeypatch):
    monkeypatch.setenv("FIRSTDRAFTS_OUT", str(tmp_path / "out"))
    slug = "synthetic-judge"
    out = tmp_path / "out" / slug
    out.mkdir(parents=True)
    rows = [{"unit_id": f"U{1 + i % 4}", "target_no": str(i + 1), "surface": f"λ{i}", "dilemma_lemma": f"lemma{i}", "odycy_lemma": "",
             "lsj_entry_id": f"e{i}", "lsj_headword": f"λ{i}", "lsj_entry_text": f"a {w}, the {w} of beasts", "greek_sentence": f"σ{i}",
             "rendering_A": w, "rendering_B": w} for i, w in enumerate(BJ_WORDS)]
    with (out / "term_table.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=BJ_FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    monkeypatch.setattr(checks, "work_config", lambda s: {"slug": s, "galen": True})
    return slug, out


def test_build_small_judge_sheet(tmp_path, judge_work):
    slug, out = judge_work
    kp = tmp_path / "key_new.csv"
    checks.cmd_build_judge(slug, kp, 7, None, "v03", {"U2"}, "new")
    assert not (out / "judge_sheet.jsonl").exists() and not (out / "judge_requests.jsonl").exists()
    sheet = [json.loads(x) for x in (out / "judge_sheet_new.jsonl").read_text(encoding="utf-8").splitlines()]
    key = list(csv.DictReader(kp.open(encoding="utf-8")))
    real = [k for k in key if k["kind"] == "real"]
    assert real and {k["unit_id"] for k in real} == {"U2"} and len(real) == 12      # 6 targets in U2, two renderings each
    assert sum(k["kind"] == "anchor" for k in key) == 10 and sum(k["kind"] == "plant" for k in key) == 10
    assert len(sheet) == len(key) == 32
    meta = json.loads((out / "judge_sheet_meta_new.json").read_text(encoding="utf-8"))
    assert meta["tag"] == "new" and meta["units"] == ["U2"] and meta["n_real"] == 12
    groups = [json.loads(x) for x in (out / "judge_requests_new.jsonl").read_text(encoding="utf-8").splitlines()]
    assert sum(len(g["item_ids"]) for g in groups) == 32


def test_build_small_judge_sheet_refuses_unknown_units_or_a_missing_tag(tmp_path, judge_work):
    slug, out = judge_work
    with pytest.raises(SystemExit):
        checks.cmd_build_judge(slug, tmp_path / "k.csv", 7, None, "v03", {"U9"}, "new")
    with pytest.raises(SystemExit):
        checks.cmd_build_judge(slug, tmp_path / "k.csv", 7, None, "v03", {"U2"}, None)
