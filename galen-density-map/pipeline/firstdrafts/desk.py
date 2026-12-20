"""Desk notes: a fresh draft made with a scholar's desk open, and the notes it left (2026-12-20).

The two published renderings were made blind: each translator saw the Greek and nothing else. For a sample of 100
passages a third draft was made the way a reader with books on the desk would work. The model was given the passage,
its neighbouring passages, the Latin translation printed in Kühn's edition (read by OCR from the scans), the full LSJ
entry of each hard word, a few other places in Galen where the word occurs, and for Simple Drugs 6-11 the matching
chapter of Dioscorides. It was told to work out the grammar first, settle each hard word from that evidence, translate
the Greek as printed, and write down each decision: the Greek, the English chosen, what decided it, and a sentence
of reasoning, including where the Latin points to a different reading.

The draft and its notes are kept per work in `outputs/firstdrafts/<slug>/desk_notes.json` and shown under the passage
by page.py. They are machine-made and not checked by a scholar; they do not change either rendering and do not count
in the unit verdict.

    python pipeline/firstdrafts/desk.py ingest --drafts out/D --inputs desk

`ingest` writes the per-work files from the run's batch files (drafts and the desk inputs that name each unit's work).
"""
from __future__ import annotations

import argparse
import html
import json
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "outputs" / "firstdrafts"
FILE = "desk_notes.json"
MODEL = "fable-5-2"
BY = {"grammar": "the grammar", "context": "the context", "latin": "Kühn's Latin", "lsj": "the LSJ entry",
      "parallel": "a parallel in Galen", "dioscorides": "Dioscorides"}
ABOUT = ("Desk notes, 2026-12-20: a third draft of the passage, made by a language model given the neighbouring "
         "passages, the Latin translation printed in Kühn's edition (read by OCR from the scans), the LSJ entries of the "
         "hard words, other places in Galen where they occur and, for Simple Drugs 6-11, the matching chapter of "
         "Dioscorides; with the note it left on each decision. Made for a sample of passages only (sample_units). "
         "Machine-made, not reviewed by a scholar; the published renderings are unchanged and the unit verdict does not "
         "count it.")
NOTE = "a third machine draft made with Kühn's Latin, LSJ and parallel passages open; not checked by a scholar"
METH = (" Desk notes, added 2026-12-20: for a sample of passages a third draft was made by a model given the "
        "neighbouring passages, Kühn's Latin, the LSJ entries of the hard words and parallel passages, and told to note "
        "what decided each choice. The draft and its notes are shown under the passage; they do not change the "
        "renderings or the unit verdict (firstdrafts_v06_desk_note.md).")


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def load(out: Path) -> dict[str, dict]:
    """Desk draft and notes per unit id for the work folder `out`; empty when the work has no desk_notes.json."""
    p = Path(out) / FILE
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("units", {})


def notes_html(d: dict | None, src_lang: str = "grc") -> str:
    """The desk line of one passage, with the draft and each note below it. Empty when the passage has none."""
    if not d or not (d.get("translation") or d.get("notes")):
        return ""
    lis = []
    for n in d.get("notes") or []:
        lis.append(f'<li><span lang={src_lang}>{esc(n.get("greek", ""))}</span> · “{esc(n.get("english", ""))}” · decided from '
                   f'{esc(BY.get(n.get("decided_by", ""), n.get("decided_by", "")))}.<br>{esc(n.get("note", ""))}</li>')
    un = d.get("uncertain_greek") or []
    unsure = f' Unsure of: <span lang={src_lang}>{esc(", ".join(un))}</span>.' if un else ""
    return (f'<div class="flags desk">Desk notes ({NOTE}): {len(lis)} decision{"" if len(lis) == 1 else "s"} noted.{unsure}</div>'
            f'<details class=fl><summary>The desk draft and its notes ({len(lis)})</summary>'
            f'<p class=deskdraft>{esc(d.get("translation", ""))}</p><ul>{"".join(lis)}</ul></details>')


def ingest(drafts: Path, inputs: Path, out: Path = OUT) -> dict[str, int]:
    work_of: dict[str, str] = {}
    for p in sorted(Path(inputs).glob("batch*.json")):
        for x in json.loads(p.read_text(encoding="utf-8")):
            work_of[x["unit_id"]] = x["work"]
    per: dict[str, dict[str, dict]] = defaultdict(dict)
    for p in sorted(Path(drafts).glob("batch*.json")):
        for r in json.loads(p.read_text(encoding="utf-8")):
            per[work_of[r["unit_id"]]][r["unit_id"]] = {
                "translation": r.get("translation", ""), "uncertain_greek": r.get("uncertain_greek") or [],
                "notes": [{k: n.get(k, "") for k in ("greek", "english", "decided_by", "note")} for n in r.get("decisions") or []]}
    counts = {}
    for wk, units in per.items():
        doc = {"about": ABOUT, "run": "scholar-desk pilot, 2026-12-20", "model": MODEL,
               "sample_units": sorted(units), "units": {u: units[u] for u in sorted(units)}}
        (out / wk / FILE).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        counts[wk] = sum(len(v["notes"]) for v in units.values())
    return counts


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest")
    i.add_argument("--drafts", required=True)
    i.add_argument("--inputs", required=True)
    a = ap.parse_args()
    for k, v in ingest(Path(a.drafts), Path(a.inputs)).items():
        print(k, v)


if __name__ == "__main__":
    main()
