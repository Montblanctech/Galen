"""Book-opening guard for the First Drafts units (added 2026-12-15 after Sean Coughlin's report on Simple Drugs 6-11).

The bug it guards against: a book's title and preface had no unit marker of their own, so they were glued to the
last entry of the book before. On the site each book's opening lines sat under the previous book, and book 6's
preface, glued to book 5, was dropped by the keep filter. The fix (`marker_ref` on the book level, books taken from
the words) is in generic.py and units.py; this module makes sure the bug cannot come back unnoticed.

It runs automatically in three places:

  * generic.build and units.py, before units.jsonl is written      -> check_tokens (needs the source TEI)
  * translate.py build, before any translation request is written  -> check_units  (published units.jsonl)
  * CI on every push and pull request (tests/test_book_openings.py) -> check_units on every published work

Rules, from the token stream (check_tokens):
  T1  no unit holds words of two books
  T2  every word of a kept book lands in a kept unit (nothing of a book's opening is silently dropped)
  T3  every kept book has at least one unit

Rules, from units.jsonl (check_units):
  U1  a unit lists at most one book
  U2  books come in one unbroken run each (a book does not reappear after the next one starts)
  U3  where unit refs start with the book ("{book}.{chapter}.{n}"), a unit's first ref is in its own book
  U4  where the book level has a marker_ref ("{book}.pr"), each book's first unit starts at that marker, so the
      preface opens the book
  U5  where the work keeps only some books, every kept book has units

`python book_openings.py` checks every published work and exits 1 on any problem.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GDM = HERE.parents[1]
FIX = ("set \"marker_ref\": \"{book}.pr\" on the book level of the config so each book opens a unit of its own "
       "(see configs/simpl-med-6-11.json)")


def _book_level(ucfg: dict | None) -> dict | None:
    for lv in (ucfg or {}).get("levels", []):
        if lv.get("name") == "book":
            return lv
    return None


def check_tokens(toks: list[dict], boundaries: list[int], keep_vals: set | None = None) -> list[str]:
    """Problems in a split token stream (tei_tokens + unit_boundaries), before the keep filter. Empty list = fine."""
    problems: list[str] = []
    kept_books: set = set()
    for a, b in zip(boundaries, boundaries[1:]):
        seg = toks[a:b]
        words = [t for t in seg if not t.get("pb")]
        books = list(dict.fromkeys(t.get("book") for t in words if t.get("book")))
        where = next((t["page"] for t in seg if t.get("page")), None) or f"token {a}"
        if len(books) > 1:
            first_other = next(t for t in words if t.get("book") == books[1])
            opening = " ".join(t["surface"] for t in words if t.get("book") == books[1])[:80]
            problems.append(f"T1 unit at {where} holds words of books {books}: book {books[1]} opens with "
                            f"'{opening}' inside a unit of book {books[0]} (first such word: {first_other['surface']}); {FIX}")
        if keep_vals is not None:
            if books and set(books) <= keep_vals:
                kept_books.update(books)
            else:
                lost = [t["surface"] for t in words if t.get("book") in keep_vals]
                if lost:
                    problems.append(f"T2 unit at {where} would be dropped by the keep filter but holds {len(lost)} words of "
                                    f"kept book(s) {sorted({t.get('book') for t in words if t.get('book') in keep_vals})}: "
                                    f"'{' '.join(lost)[:80]}'; {FIX}")
    if keep_vals is not None:
        for bk in sorted(keep_vals - kept_books, key=str):
            problems.append(f"T3 kept book {bk} has no units")
    return problems


def check_units(units: list[dict], ucfg: dict | None = None, slug: str = "") -> list[str]:
    """Problems in a published units list. ucfg is the work's "unit" config when it has one (generic works)."""
    p: list[str] = []
    tag = f"{slug}: " if slug else ""
    lv = _book_level(ucfg)
    ref = ((ucfg or {}).get("break") or {}).get("ref", "")
    seen_done: set = set()
    current = None
    first_unit: dict[str, dict] = {}
    for u in units:
        books = u.get("books") or []
        if len(books) > 1:
            p.append(f"{tag}U1 {u['unit_id']} lists books {books}: a book's opening is filed under the book before")
        if not books:
            continue
        bk = books[0]
        if bk != current:
            if bk in seen_done:
                p.append(f"{tag}U2 {u['unit_id']}: book {bk} comes back after book {current} started")
            if current is not None:
                seen_done.add(current)
            current = bk
            first_unit.setdefault(bk, u)
        if ref.startswith("{book}") and u.get("pages"):
            head = str(u["pages"][0]).split(".")[0]
            if head != str(bk):
                p.append(f"{tag}U3 {u['unit_id']} starts at ref {u['pages'][0]} but is filed under book {bk}")
    if lv and lv.get("marker_ref"):
        for bk, u in first_unit.items():
            want = lv["marker_ref"].replace("{book}", str(bk))
            if "{" in want:      # marker_ref names a deeper level: only its book part can be checked
                continue
            if not u.get("pages") or str(u["pages"][0]) != want:
                got = u["pages"][0] if u.get("pages") else None
                p.append(f"{tag}U4 book {bk} opens with {u['unit_id']} (first ref {got}), not with its preface marker {want}")
    keep = (ucfg or {}).get("keep")
    if keep and keep.get("level") == "book":
        for bk in keep["values"]:
            if str(bk) not in {str(b) for b in first_unit}:
                p.append(f"{tag}U5 kept book {bk} has no units")
    return p


def unit_config(slug: str) -> dict | None:
    """The "unit" config of a generic work (configs/<slug>.json), or None for a page-based Galen work."""
    path = HERE / "configs" / f"{slug}.json"
    if not path.exists():
        return None
    try:
        from generic import load_config  # noqa: E402  (lxml)
        return load_config(path)["unit"]
    except (ImportError, KeyError):      # no lxml, or a config of another kind (e.g. simpl-med.json, a book map)
        return json.loads(path.read_text(encoding="utf-8")).get("unit")


def require(problems: list[str], what: str) -> None:
    """Stop the stage when the guard found anything."""
    if problems:
        raise SystemExit(f"book-opening check failed for {what} ({len(problems)} problem(s)):\n  " + "\n  ".join(problems))


def check_published(root: Path | None = None) -> list[str]:
    root = root or GDM / "outputs" / "firstdrafts"
    out: list[str] = []
    for f in sorted(root.glob("*/units.jsonl")):
        units = [json.loads(line) for line in f.read_text(encoding="utf-8").splitlines() if line.strip()]
        out += check_units(units, unit_config(f.parent.name), f.parent.name)
    return out


def main() -> None:
    sys.path.insert(0, str(HERE))
    problems = check_published(Path(sys.argv[1]) if len(sys.argv) > 1 else None)
    for line in problems:
        print(line)
    print(f"book-opening check: {len(problems)} problem(s)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
