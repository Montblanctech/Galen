"""Check (f): the renderings read against Kühn's Latin (2026-12-20).

Kühn's edition prints a Latin translation facing the Greek. A model reader was given a passage's Greek, its
neighbouring passages, both renderings and the Latin read by OCR from the scans of the passage's Kühn pages, and asked
to list places where a rendering does not fit the Greek context or the Latin. Sean Coughlin's southernwood case
(Simple Drugs 6.1.1: both renderings "rubbing" for τρίψις, Kühn "pulvis", a powder) is the kind of place it is for:
the two renderings agree, so checks (a)-(c) pass.

The check has so far been run on a sample of 100 passages in thirteen works. Its flags are kept per work in
`outputs/firstdrafts/<slug>/latin_check.json` and shown under the passage by page.py. They are places to look, not
confirmed errors, and they do not count in the unit verdict.

    python pipeline/firstdrafts/latin.py ingest --flags v03_flags_filtered.json --units pilot_units.json [--key answer_key_v2.json]

`ingest` writes the per-work files from the run's output: the kept flags, minus any the answer key judged false.
"""
from __future__ import annotations

import argparse
import html
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "outputs" / "firstdrafts"
FILE = "latin_check.json"
FIELDS = ("greek", "drafts", "type", "severity", "clash_greek", "clash_latin", "fits", "reason")
ABOUT = ("Check (f), 2026-12-20: places where a model reader, given the Greek context and the Latin translation printed "
         "in Kühn's edition (read by OCR from the scans), found that a rendering does not fit. Run on a sample of "
         "passages only (sample_units). Machine-made, not reviewed by a scholar; not counted in the unit verdict. "
         "clash_latin is the Latin as the OCR read it.")
NOTE = "machine check against the Latin printed in Kühn; places to look, not confirmed errors"
METH = (" Check (f), added 2026-12-20: a model reader compared both renderings with the Greek context and with the Latin "
        "translation printed in Kühn's edition (read by OCR from the scans), so far for a sample of passages only. What it "
        "raised is shown under the passage as places to look; it does not count in the unit verdict "
        "(firstdrafts_v05_latin_note.md).")
KIND = {"mis-sense": "sense", "identity": "identification", "structure": "construction"}


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def key_of(s: str) -> str:
    """Accent-blind, case-blind letters of a Greek word or phrase, final sigma folded."""
    d = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in d if c.isalpha()).lower().replace("ς", "σ")


def load(out: Path) -> dict[str, list[dict]]:
    """Flags per unit id for the work folder `out`; empty when the work has no latin_check.json."""
    p = Path(out) / FILE
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8")).get("units", {})


def flags_html(items: list[dict], src_lang: str = "grc") -> str:
    """The Latin-check line of one passage, with each flag set out below it. Empty when there is none."""
    if not items:
        return ""
    head = "; ".join(f'<span lang={src_lang}>{esc(i["greek"])}</span> ({esc(", ".join(i.get("drafts") or []))})' for i in items)
    lis = []
    for i in items:
        lat = (f' Kühn\'s Latin, as the OCR reads the scan: <i lang=la>{esc(i["clash_latin"])}</i>.' if i.get("clash_latin")
               else " From the Greek context; no Latin words quoted.")
        ctx = f' Beside: <span lang={src_lang}>{esc(i["clash_greek"])}</span>.' if i.get("clash_greek") else ""
        lis.append(f'<li><span lang={src_lang}>{esc(i["greek"])}</span> · rendering {esc(" and ".join(i.get("drafts") or []))} · '
                   f'{esc(KIND.get(i.get("type", ""), i.get("type", "")))}.{lat}{ctx}'
                   f'<br>Fits better: {esc(i.get("fits", ""))}<br>{esc(i.get("reason", ""))}</li>')
    return (f'<div class="flags latin">Kühn\'s Latin check ({NOTE}): {head}.</div>'
            f'<details class=fl open><summary>What the check found ({len(items)})</summary><ul>{"".join(lis)}</ul></details>')


def ingest(flags_path: Path, units_path: Path, key_path: Path | None, out: Path = OUT) -> dict[str, int]:
    work_of = {x["unit_id"]: x["work"] for x in json.loads(Path(units_path).read_text(encoding="utf-8"))}
    false: list[tuple[str, str]] = []   # (unit, stem) of the answer key's items labelled false
    if key_path:
        for it in json.loads(Path(key_path).read_text(encoding="utf-8"))["items"]:
            if it.get("label") == "false":
                false.append((it["unit"], key_of(it["stem"])))
    per: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    dropped = 0
    for f in json.loads(Path(flags_path).read_text(encoding="utf-8"))["kept"]:
        if any(u == f["unit"] and st in key_of(f["greek"]) for u, st in false):
            dropped += 1
            continue
        per[work_of[f["unit"]]][f["unit"]].append({k: f.get(k, "") for k in FIELDS})
    counts = {"_dropped_false": dropped}
    sample = defaultdict(list)
    for uid, wk in work_of.items():
        sample[wk].append(uid)
    for wk, ids in sample.items():
        if not per.get(wk):
            continue
        doc = {"about": ABOUT, "run": "context check v0.3 with Kühn's Latin, 2026-12-15", "sample_units": sorted(ids),
               "units": {u: per[wk][u] for u in sorted(per.get(wk, {}))}}
        (out / wk / FILE).write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        counts[wk] = sum(len(v) for v in doc["units"].values())
    return counts


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest")
    i.add_argument("--flags", required=True)
    i.add_argument("--units", required=True)
    i.add_argument("--key")
    a = ap.parse_args()
    for k, v in ingest(Path(a.flags), Path(a.units), Path(a.key) if a.key else None).items():
        print(k, v)


if __name__ == "__main__":
    main()
