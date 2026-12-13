"""Shared doubts: the words of the source that both translators said they were unsure of (proposed check e, 2026-12-13).

Each translator returns, beside its rendering, a list of source words or phrases it was unsure of (`uncertain_greek`,
`uncertain_latin`). Until now the page printed the two lists in small type over the columns and no check read them, so a
passage could pass all three checks with both translators unsure of the same word. Sean Coughlin's reading of Simple
Drugs 6.1.1 (southernwood) is the case: both models listed τρίψις and εἰληφυῖα, both rendered τρίψις "rubbing" where
the context wants a powder, and the unit passed (a), (b) and (c). A word the two models agree on is not a word they
understood: when both say they are unsure of it, that is the strongest pointer the pipeline has to where a reader must
slow down, and it is the place where agreement checks (b) and (c) are blind by construction.

A shared doubt is an entry of A's list and an entry of B's list that are the same on accent-blind, punctuation-blind
keys, or where one is a single word that occurs in the other. Recorded per unit as `e` in checks.json:
{"shared": [...], "A": [...], "B": [...], "verdict": "doubt" | "none"}.

    python doubts.py report <slug> ...            counts only; writes nothing
    python doubts.py apply <slug> ... [--verdict] adds `e` to checks.json; with --verdict a unit that passes but has a
                                                  shared doubt is "doubt", not "pass" (the verdict before is kept as
                                                  `verdict_without_e`)

Without --verdict the unit verdicts are unchanged: `e` is reported beside them, as (d) and memory consistency are.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import out_dir, read_jsonl  # noqa: E402

RENDERINGS = {"A": "fable-5-1", "B": "opus-5-5"}
# Whether a shared doubt turns a passing unit into "doubt". Off until the rule is adopted (see firstdrafts_v04_doubt_note.md).
APPLY_TO_VERDICT = False
KEYS = ("uncertain_greek", "uncertain_latin")


def dkey(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"[^\w\s]", "", s).lower().replace("ς", "σ")
    return " ".join(s.split())


def doubt_list(row: dict | None) -> list[str]:
    resp = (row or {}).get("response") or {}
    if not isinstance(resp, dict):
        return []
    for k in KEYS:
        if resp.get(k):
            return [str(x) for x in resp[k] if str(x).strip()]
    return []


def shared_doubts(a: list[str], b: list[str]) -> list[str]:
    """The entries both lists name, in A's order and A's spelling (the shorter of two matched entries is kept)."""
    out, seen = [], set()
    kb = [(dkey(y), y) for y in b]
    for x in a:
        kx = dkey(x)
        if not kx:
            continue
        for ky, y in kb:
            if not ky:
                continue
            if kx == ky or (" " not in kx and kx in ky.split()) or (" " not in ky and ky in kx.split()):
                keep = x if len(kx) <= len(ky) else y
                if dkey(keep) not in seen:
                    seen.add(dkey(keep))
                    out.append(keep)
    return out


def unit_doubts(slug: str) -> dict[str, dict]:
    out = out_dir(slug)
    rend = {t: {r["unit_id"]: r for r in read_jsonl(out / f"renderings_{s}.jsonl")} for t, s in RENDERINGS.items()}
    res = {}
    for uid in set(rend["A"]) | set(rend["B"]):
        a, b = doubt_list(rend["A"].get(uid)), doubt_list(rend["B"].get(uid))
        sh = shared_doubts(a, b)
        res[uid] = {"shared": sh, "A": a, "B": b, "verdict": "doubt" if sh else "none"}
    return res


def apply(slug: str, verdict: bool, write: bool = True) -> Counter:
    p = out_dir(slug) / "checks.json"
    ch = json.loads(p.read_text(encoding="utf-8"))
    e = unit_doubts(slug)
    n = Counter()
    for uid, u in ch["units"].items():
        before = u.get("verdict_without_e", u.get("verdict"))
        ue = e.get(uid, {"shared": [], "A": [], "B": [], "verdict": "none"})
        n["units"] += 1
        n[f"before_{before}"] += 1
        if ue["shared"]:
            n["shared"] += 1
            n[f"shared_{before}"] += 1
        if not write:
            continue
        u["e"] = ue
        if verdict:
            u["verdict_without_e"] = before
            u["verdict"] = "doubt" if (before == "pass" and ue["shared"]) else before
        elif "verdict_without_e" in u:
            u["verdict"] = u.pop("verdict_without_e")
    if write:
        s = ch.setdefault("summary", {})
        s["e_shared_doubt"] = {"units_with_shared_doubt": n["shared"], "of_units": n["units"],
                               "passing_units_with_shared_doubt": n["shared_pass"], "applied_to_verdict": verdict,
                               "rule": "doubts.py (2026-12-13): an entry both translators list as unsure"}
        s["unit_verdicts"] = dict(Counter(u["verdict"] for u in ch["units"].values()))
        if verdict:
            s["unit_verdicts_without_e"] = dict(Counter(u["verdict_without_e"] for u in ch["units"].values()))
        else:
            s.pop("unit_verdicts_without_e", None)
        p.write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    return n


def main() -> None:
    args = sys.argv[1:]
    if not args or args[0] not in ("report", "apply"):
        sys.exit(__doc__)
    cmd, verdict = args[0], "--verdict" in args
    slugs = [a for a in args[1:] if not a.startswith("--")]
    tot = Counter()
    for slug in slugs:
        n = apply(slug, verdict, write=(cmd == "apply"))
        tot.update(n)
        print(f"{slug}: {n['units']} units, {n['shared']} with a shared doubt; passing units with one: {n['shared_pass']} of {n['before_pass']}")
    if len(slugs) > 1:
        print(f"all: {tot['units']} units, {tot['shared']} with a shared doubt; passing units with one: {tot['shared_pass']} of {tot['before_pass']}")


if __name__ == "__main__":
    main()
